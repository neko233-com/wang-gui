## 1. Passive hover
- [x] 1.1 Add the opt-in and document the sample lifetime.
- [x] 1.2 Check source isolation and sampling in both Wang test backends.
- [x] 1.3 Verify a popup in the native editor window without resize zones.

Windows x64: 9/9 interpreted and 9/9 native, zero unsupported. The Editor integration harness (tests/toolbar_groups.ps1) passed passive hover on visible, filtered and scrolled rows with no resize zones, preserved keyboard selection while idle and disabled the opt-in after Escape. See sibling BlackEngine-Editor/build/toolbar-groups-7fe714507de144d483956d9871d43f47/test.log and hover.png. The standalone resize_hwnd probe passed on RTX 5070 Ti OpenGL (build/hover-57588be6ea3b4b13a0b5c67ca2222740/wang-gui.exe).
