# Scroll motion foundation (development source)

Pure Wang 1.0.11, owner-local two-axis Q8 backing-pixel motion. No native
capture request, pointer injection, compositor or multi-touch provider claim.
A caller routes exact admitted observations to its selected scroll owner,
uses a monotone sequence and monotone microsecond clock, and explicitly
cancels on focus/visibility/reset/capture or target change. Use
CancelObserved with the actual observation or reset barrier sequence/time
to keep delayed older events from being applied. A purely programmatic
Cancel has no invented provider high-water mark; the application must stop
routing stale observations (or replace the owner revision). Revision changes
reconfigure virtual extents and stop gestures/coasting. Direct programmatic
seek and reduced-motion policy are explicit. Before using the input facade, explicitly BindSurface once; a different
surface is refused even with a newer provider sequence. An owner lifetime
does not rebind to another surface without a new model. Direct pure methods
remain caller-authoritative.

Direct wheel/trackpad deltas are applied as received, including any OS
momentum already in observations. Clamps consume only the in-range distance
and return signed residuals for one parent routing step; no synthetic wheel
momentum. An explicitly captured drag has a monotonically increasing session,
bounded pointer coordinates, measured consumed velocity, a fresh velocity
window and explicit observed release. No capture loss or focus reset
fabricates a release or coast. A competing wheel while dragging returns
residual and does not move the owner.

Inertia uses the integer floor of the continuous constant-deceleration
integral from the release, not an accumulated frame delta. Both axis stop
times have a five-second hard cap; speed/deceleration are bounded to signed
32-bit magnitude, coordinate and extent arithmetic is checked in signed
64-bit. Split quotient/remainder avoids intermediate overflow and preserves
monotonicity even around nonintegral physical stops. At an edge, each axis
stops and returns only the current tick residual once: parent behavior is
caller policy, and residual size across an edge depends on that tick's
partition. No claim of spring/elastic overscroll or nested kinetic transfer.
Reduced motion cancels coasting without disabling ordinary wheel/drag.

The reducer stores a fixed amount of per-owner state, with detached result
and status objects; frame allocation/performance has not been measured.
Tests cover extreme virtual coordinates without large memory, stale events and
sessions, residual, captured drag, frame partition, edges, reduced motion and
near-maximum clock. Independent static review and actual official Mac ARM64 Wang 1.0.11 CWANG=0
VM/WBC/native passed; see [Official1011.md](Official1011.md). No older
compiler fallback.
