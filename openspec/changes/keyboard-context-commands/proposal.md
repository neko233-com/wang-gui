## Why
Dispatching Shift+F10 or the Menu key to DefWindowProc before an editor sees it can enter a native modal menu loop.

## What Changes
- Route addressed keyboard context commands in the existing opt-in desktop pump.
- Pair press and release without changing ordinary F10 or other system messages.

## Capabilities
### New Capabilities
- `keyboard-context-commands`: single-shot keyboard menu commands.

## Impact
Wang Windows host and desktop clients of poll_shift_alt with a valid letter. No application API signature change.
