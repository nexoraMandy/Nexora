// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

// NEXORA: can this token be bought, moved and sold in its own pool? (28/12/2026)
// This contract is never deployed. Its code is lent to an address for the length of one eth_call (a state override), buys the token
// in the real pool, sends a tenth of it to a new address, sells the rest and answers with what arrived at each step. Lent to the
// address of a real holder (`quoteIn` = 0) it sells what that wallet really has, so a list that blocks wallets shows too.
// Nothing here can move money: an eth_call changes nothing. Compile: node scripts/radar/probe/build.cjs SOLC_DIR
interface IERC20 {
  function balanceOf(address) external view returns (uint256);
}

struct Key { address c0; address c1; uint24 fee; int24 spacing; address hooks; }
struct Swap { bool zeroForOne; int256 amount; uint160 limit; }

interface IManager {
  function unlock(bytes calldata) external returns (bytes memory);
  function swap(Key memory, Swap memory, bytes calldata) external returns (int256);
  function take(address, address, uint256) external;
  function sync(address) external;
  function settle() external payable returns (uint256);
}
interface IPool3 {
  function swap(address, bool, int256, uint160, bytes calldata) external returns (int256, int256);
}
interface IPair {
  function getReserves() external view returns (uint112, uint112, uint32);
  function swap(uint256, uint256, address, bytes calldata) external;
}

contract Probe {
  // want: tokens the pool says it gave; got: tokens that arrived; sent/moved: the transfer to a new address; sold: tokens sent to the
  // pool; paid: tokens the pool received; back: what the sale gave (quote); step: the last step done; why: the error of the next one
  struct R { uint256 want; uint256 got; uint256 sent; uint256 moved; uint256 sold; uint256 paid; uint256 back; uint256 step; bytes why; }
  error Out(bytes r);

  uint160 constant LO = 4295128740;
  uint160 constant HI = 1461446703485210103287273052203988822378723970341;
  address constant FRESH = 0x00000000000000000000000000000000ba5Eba11;

  receive() external payable {}

  // ---- Uniswap v4: everything inside one unlock, which ends in a revert that carries the answer (nothing has to be paid)
  function v4(IManager m, Key memory k, address token, uint256 quoteIn, uint256 most) external returns (R memory r) {
    try m.unlock(abi.encode(m, k, token, quoteIn, most)) returns (bytes memory) {} catch (bytes memory e) {
      if (e.length > 4 && bytes4(e) == Out.selector) { assembly { e := add(e, 0x04) } return abi.decode(abi.decode(_tail(e), (bytes)), (R)); }
      r.why = e;
    }
  }
  function _tail(bytes memory e) private pure returns (bytes memory o) {      // e starts 4 bytes in: its length word is made of the data before it
    uint256 n; assembly { n := mload(sub(e, 0x04)) }
    n -= 4; o = new bytes(n);
    assembly { for { let i := 0 } lt(i, n) { i := add(i, 32) } { mstore(add(add(o, 32), i), mload(add(add(e, 32), i))) } }
  }
  function unlockCallback(bytes calldata d) external returns (bytes memory) {
    (IManager m, Key memory k, address token, uint256 quoteIn, uint256 most) = abi.decode(d, (IManager, Key, address, uint256, uint256));
    R memory r; bool t0 = k.c0 == token;
    if (quoteIn > 0) {
      try m.swap(k, Swap(!t0, -int256(quoteIn), t0 ? HI : LO), "") returns (int256 x) { r.want = _side(x, t0); } catch (bytes memory e) { r.why = e; _out(r); }
      r.step = 1;
      uint256 b = IERC20(token).balanceOf(address(this));
      try m.take(token, address(this), r.want) {} catch (bytes memory e) { r.why = e; _out(r); }
      r.got = IERC20(token).balanceOf(address(this)) - b;
      if (!_move(token, r)) _out(r);
    }
    r.sold = IERC20(token).balanceOf(address(this)); if (r.sold > most) r.sold = most;
    // in the order of the routers people use: the trade first, the payment after it (some tokens only let themselves be paid into the
    // vault while a trade of their pool is open)
    try m.swap(k, Swap(t0, -int256(r.sold), t0 ? LO : HI), "") returns (int256 x) { r.back = _side(x, !t0); r.step = 3; } catch (bytes memory e) { r.why = e; _out(r); }
    m.sync(token);
    (bool ok, bytes memory w) = _send(token, address(m), r.sold);
    if (!ok) { r.why = w; _out(r); }
    r.paid = m.settle(); r.step = 4;
    _out(r);
    return "";
  }
  function _side(int256 x, bool zero) private pure returns (uint256) { int128 v = zero ? int128(x >> 128) : int128(x); return v > 0 ? uint256(int256(v)) : 0; }
  function _out(R memory r) private pure { revert Out(abi.encode(r)); }

  // ---- Uniswap v3 and its forks: the pool asks for the payment in a callback, whatever its name is
  function v3(address pool, address token, address quote, bool t0, uint256 quoteIn, uint256 most) external returns (R memory r) {
    if (quoteIn > 0) {
      if (!_fund(quote, quoteIn)) { r.why = "fund"; return r; }
      uint256 b = IERC20(token).balanceOf(address(this));
      try IPool3(pool).swap(address(this), !t0, int256(quoteIn), t0 ? HI : LO, abi.encode(quote)) returns (int256 a, int256 c) { r.want = uint256(-(t0 ? a : c)); } catch (bytes memory e) { r.why = e; return r; }
      r.got = IERC20(token).balanceOf(address(this)) - b; r.step = 1;
      if (!_move(token, r)) return r;
    }
    r.sold = IERC20(token).balanceOf(address(this)); if (r.sold > most) r.sold = most;
    uint256 p = IERC20(token).balanceOf(pool); r.step = 2;
    try IPool3(pool).swap(address(this), t0, int256(r.sold), t0 ? LO : HI, abi.encode(token)) returns (int256 a, int256 c) { r.back = uint256(-(t0 ? c : a)); r.step = 4; } catch (bytes memory e) { r.why = e; return r; }
    r.paid = IERC20(token).balanceOf(pool) - p;
  }
  fallback() external payable {
    (int256 a, int256 c, bytes memory d) = abi.decode(msg.data[4:], (int256, int256, bytes));
    (bool ok, bytes memory w) = _send(abi.decode(d, (address)), msg.sender, uint256(a > 0 ? a : c));
    if (!ok) assembly { revert(add(w, 32), mload(w)) }
  }

  // ---- Uniswap v2 and its forks (`bps` = the fee of the pair; a pair that quotes by itself is asked)
  function v2(address pair, address token, address quote, bool t0, uint256 quoteIn, uint256 most, uint256 bps) external returns (R memory r) {
    if (quoteIn > 0) {
      if (!_fund(quote, quoteIn)) { r.why = "fund"; return r; }
      (bool sent, bytes memory e1) = _send(quote, pair, quoteIn);
      if (!sent) { r.why = e1; return r; }
      r.want = _quote(pair, quote, !t0, quoteIn, bps);
      uint256 b = IERC20(token).balanceOf(address(this));
      try IPair(pair).swap(t0 ? r.want : 0, t0 ? 0 : r.want, address(this), "") {} catch (bytes memory e) { r.why = e; return r; }
      r.got = IERC20(token).balanceOf(address(this)) - b; r.step = 1;
      if (!_move(token, r)) return r;
    }
    r.sold = IERC20(token).balanceOf(address(this)); if (r.sold > most) r.sold = most;
    uint256 p = IERC20(token).balanceOf(pair);
    (bool ok, bytes memory w) = _send(token, pair, r.sold);
    if (!ok) { r.why = w; return r; }
    r.paid = IERC20(token).balanceOf(pair) - p; r.step = 3;
    uint256 o = _quote(pair, token, t0, r.paid, bps); p = IERC20(quote).balanceOf(address(this));
    try IPair(pair).swap(t0 ? 0 : o, t0 ? o : 0, address(this), "") { r.back = IERC20(quote).balanceOf(address(this)) - p; r.step = 4; } catch (bytes memory e) { r.why = e; }
  }
  function _quote(address pair, address tin, bool zero, uint256 x, uint256 bps) private view returns (uint256) {
    (bool ok, bytes memory d) = pair.staticcall(abi.encodeWithSignature("getAmountOut(uint256,address)", x, tin));
    if (ok && d.length == 32) return abi.decode(d, (uint256));
    (uint112 a, uint112 c,) = IPair(pair).getReserves();
    (uint256 i, uint256 o) = zero ? (uint256(a), uint256(c)) : (uint256(c), uint256(a));
    x = x * (10000 - bps); return x * o / (i * 10000 + x);
  }

  // ---- a wallet that locked its own tokens (1/1/2027, $PRIM): it undoes what it signed itself and then sells. The answer is the one of the sale
  function undo(address token, bytes[] calldata calls, bytes calldata sale) external {
    for (uint256 i = 0; i < calls.length; i++) { (bool done,) = token.call(calls[i]); done; }      // one already undone fails, and the sale says the rest
    (bool ok, bytes memory w) = address(this).call(sale);
    assembly { switch ok case 0 { revert(add(w, 32), mload(w)) } default { return(add(w, 32), mload(w)) } }
  }
  // ---- does this function only answer? Asked without being allowed to write: how many bytes came back, 0 = it did not answer
  function reads(address token, bytes calldata d) external view returns (uint256) { (bool ok, bytes memory w) = token.staticcall(d); return ok ? w.length : 0; }

  // ---- shared
  function _move(address token, R memory r) private returns (bool) {
    r.sent = r.got / 10; uint256 b = IERC20(token).balanceOf(FRESH);
    (bool ok, bytes memory w) = _send(token, FRESH, r.sent);
    if (!ok) { r.why = w; return false; }
    r.moved = IERC20(token).balanceOf(FRESH) - b; r.step = 2;
    return true;
  }
  function _send(address token, address to, uint256 n) private returns (bool ok, bytes memory w) {
    (ok, w) = token.call(abi.encodeWithSignature("transfer(address,uint256)", to, n));
    if (ok && w.length >= 32 && !abi.decode(w, (bool))) ok = false;
  }
  function _fund(address quote, uint256 n) private returns (bool) {
    if (IERC20(quote).balanceOf(address(this)) >= n) return true;
    (bool ok,) = quote.call{value: n}(abi.encodeWithSignature("deposit()"));      // wrapped ETH
    return ok && IERC20(quote).balanceOf(address(this)) >= n;
  }
}
