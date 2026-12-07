# S5 Wave 2 fixes (from the M1 Studio sweep, 2026-12-07 01:30)

Evidence: `qa/ui_sweep/report.json`, screenshots `qa/ui_sweep/<device>.png` (look at `phone_16x9.png`, `ipad_4x3.png`, `pc_16x9.png`), `qa/shots/wing_back_m1.png`. UIValidate is 0 on all our ScreenGuis (Screens, Toasts, LaunchUI, RevealUI, HUD, FlightHUD) on every device — keep it at 0.

Fix first:
1. **Touch sidebar runs off the top edge.** On iPad 4:3 the `HUD.Sidebar` frame sits at y = -119 px (size 187x392) and on phone 16:9 at y = -15 px (77x163): SHOP is cut off and partly under the Roblox top bar. On touch, place the sidebar inside the safe area (below `GuiService:GetGuiInset()` / use `ScreenInsets = CoreUISafeInsets`), vertically centred on the left edge, never above y = 0 or below the thumbstick zone.
2. **Touch targets too small on phones.** Sidebar buttons are 63x19 px on a 667x375 phone and the HudMode / AutoSkip switches 26x13 px (63x31 on iPad). Minimum 44x44 px tap area on touch (pad the hit box with a transparent parent if the art must stay smaller); use `UISizeConstraint`-free Scale sizing driven by the short screen side so phones get bigger relative buttons.
3. **Truncated labels on phones**: "Dyna..." / "Auto-..." switch labels clip. Shorter labels on touch ("HUD", "Skip") or wrap.
4. PC 16:9 looks right (REF-174..185 style holds); keep it.

Then the Wave 2 brief (`S5_wave2.md`): the real screens.
Contract additions you asked for are now in CONTRACTS section 8 (BandAt order, ScreenManager.IsOpen, HUDController.GetChrome/SetMode/GetCurrencyRows, `UIModalOpen`, `HudFlightAreaPct`, toast `Text`).
