<div align="center">

# Inline Language Switcher

**The Windows 11 input language switcher, right where you type.**

A [Windhawk](https://windhawk.net) mod. When you change the keyboard language, a small panel shows up next to the text cursor instead of in the corner of the screen, the way it works on macOS.

![Windows 11](https://img.shields.io/badge/Windows-11-0078D4?logo=windows11&logoColor=white)
![Windhawk 1.7.3+](https://img.shields.io/badge/Windhawk-1.7.3%2B-3C3C3C)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

<img src="assets/demo.gif" alt="Typing Hello in Notepad, then Alt+Shift: the language panel appears under the text cursor with Ukrainian selected, and typing привіт hides it; Alt+Shift again picks Greek for γεια, and once more back to English for world" width="760">

<sub>Recorded in Notepad: Alt+Shift through English → Ukrainian → Greek → English while typing. The panel goes away on the first keystroke.</sub>

</div>

## Why

You switch the language and start typing. Which language did you get? Windows answers in the bottom-right corner of the screen, so you look away from the text, or type `ghbdsn` and find out. This mod puts the answer where your eyes already are.

<p align="center"><img src="assets/why.gif" alt="Win+Space twice in the same Notepad window. Windows 11: the language list opens in the bottom-right corner, far from the text. With the mod: the list opens right under the text cursor" width="760"><br><sub>The same keys in the same window, recorded without the mod and with it. Only the captions, key labels and the arrow are added.</sub></p>

- **At the text cursor.** The panel opens right under the blinking cursor in most apps: Notepad, web browsers, Electron apps, Telegram, the Settings app, taskbar Search and Start, Zed (after a one-time setup) (see [Where it works](#where-it-works)).
- **Never a guess.** After Alt+Shift the panel shows the new language only once Windows has really switched. If an app gets in the way of Alt+Shift and nothing changed, the panel doesn't pretend it did.
- **Out of the way.** It hides about a third of a second after you let go of the keys, or as soon as you start typing. Clicks go straight through it.
- **One panel only.** Windows' own Win+Space switcher is hidden by default and this panel follows it, so you never see two lists.
- **Looks like Windows 11.** Rounded corners, a soft shadow, your accent color, light and dark theme.
- **Your way.** List or a single entry, vertical or horizontal, full names or just ENG / УКР / 日本語, placement, size, timing and animation are all settings.

## The same panel everywhere

<p align="center"><img src="assets/everywhere.gif" alt="Alt+Shift in a browser, the Settings search box, taskbar search, the Start menu and Notepad: each time the panel opens at the text cursor" width="760"><br><sub>One Alt+Shift each, recorded in a browser, Settings, taskbar search, the Start menu and Notepad. When there is no room below the cursor, the panel opens above it. Details in <a href="#where-it-works">Where it works</a>.</sub></p>

<sub>In the three recordings above <i>Language names in their own language</i> is on and the panel stays 0.7 s (0.3 s by default) so it's easier to see.</sub>

## Styles

Pick the full list or only the language you switched to (the macOS way), and how much text each entry shows.

<div align="center">
<img src="assets/settings/modes.gif" alt="Seven display modes in use, two language switches each: vertical list, horizontal list, codes only, codes only horizontal, only the new language, only the new language as a code, and reversed order" width="760">

<sub>Every display mode, two switches each (illustration). Set them with <i>List direction</i>, <i>Show only the new language</i>, <i>Reverse language order</i> and the <i>What each entry shows</i> settings.</sub>

<sub>Below: every style in light and dark theme (illustration).</sub>

<img src="assets/styles.png" alt="All display styles in light and dark theme: list, horizontal list, codes only, codes only horizontal, only the new language, only the new language as a code" width="900">
</div>

## Install

The mod is on its way to the Windhawk catalog. Until it's there, install it as a local mod. It takes about a minute.

1. Install [Windhawk](https://windhawk.net) (version 1.7.3 or newer) and open it.
2. On Windhawk's home page click **Create a New Mod**. An editor opens with sample code.
3. Open [`mods/inline-language-switcher.wh.cpp`](mods/inline-language-switcher.wh.cpp) on GitHub (<https://github.com/Gasased/windhawk-language-selector>) and click the **Copy raw file** button (top right of the file view). Back in Windhawk, select everything in the editor (Ctrl+A) and paste (Ctrl+V).
4. Click **Compile Mod**, then **Exit Editing Mode**.

The mod starts right away, no restart or sign-out needed. Open it in Windhawk and go to the **Settings** tab to change how it looks and behaves. To remove it, disable or delete it on the same page.

## Using it

Nothing to learn. Switch languages the way you already do:

| You press | What you see |
|---|---|
| Your language hotkey, **Alt+Shift** or **Ctrl+Shift** (a quick tap) | The panel appears at the cursor with the new language highlighted, then hides. |
| Your language hotkey **held** for a moment | The panel with the current language. It moves to the new one when you release the keys and Windows switches. |
| **Shift held, Alt tapped** several times (or the other way round) | The panel stays open while you step through the languages and hides after you let go. |
| **Win+Space** | Windows' own switcher stays hidden; this panel shows its selection as you press Space (with the default *Hide it*; see [When there is no text cursor](#when-there-is-no-text-cursor) for windows without a cursor). |
| Any other shortcut or tool that switches the language while you stay in the app | The panel appears at the cursor a moment after the switch. |

The mouse passes straight through the panel, so it never gets in the way of a click. Turn off *Let the mouse pass through the panel* to hover over it and keep it open; with *Click a language to switch to it* also on, click a language in it to switch (not available with *Show only the new language*). When hovering, with the default short visible time, move the pointer onto it quickly or raise *Time visible after the keys are released*.

Picking a language from the taskbar's language indicator moves focus to the taskbar, so the panel doesn't appear for that.

The mod reads the language hotkey you chose in Windows (Settings → Time & language → Typing → Advanced keyboard settings → Input language hot keys). If that hotkey is Alt+Shift or Ctrl+Shift, and *Windows' own language switcher* is set to *Hide it* (the default), holding the keys shows the panel with the current language, and after you release them it moves to the new one as soon as Windows has really switched. If no switch happens (some programs get in the way of Alt+Shift), the panel doesn't pretend otherwise. In every other case (a different hotkey, a separate layout-switching hotkey, other tools, or the other switcher modes) the panel appears as soon as Windows reports the change, a fraction of a second later.

## Settings

All settings are in the mod's **Settings** tab in Windhawk and apply immediately. Sizes in pixels mean pixels at 100% display scaling; they grow with your Windows scaling setting. Everything drawn inside the panel (corner radius, padding, spacing) also grows with *Size (%)*; offsets and slide distance do not.

The animations below are redrawn illustrations of what each group of settings does, built from the same sizes and rules the mod uses.

### Behavior

| Setting | Default | What it does |
|---|---|---|
| Windows' own language switcher | Hide it | What to do with the switcher Windows shows for Win+Space or holding Alt and pressing Shift. **Hide it**: this panel shows its selection instead (recommended). **Show it too, moved next to the text cursor**: Windows' switcher is moved to the cursor (if there is no cursor it stays in its usual place, or goes to the mouse pointer when that no-cursor setting is on), and this panel appears only for switches without Windows' switcher, such as a quick Alt+Shift. **Show it too, where Windows puts it**: Windows' switcher is left alone, and this panel appears for the same quick switches. The instant panel and the hold preview need **Hide it**. |
| Show only the new language (like macOS) | Off | Off: the whole list with the new language highlighted. On: one entry with just the new language. |
| Hide as soon as you start typing | On | Any key other than Shift, Ctrl, Alt or Win closes the panel. |
| Let the mouse pass through the panel | On | Clicks land on whatever is under the panel. Turn it off to keep the panel open by hovering it, or to click a language. |
| Click a language to switch to it | Off | Clicking an entry switches to that language. Works only with *Let the mouse pass through the panel* off, and not with *Show only the new language*. |

The panel also stays open while you hold a key of your language hotkey (Shift, Alt or Ctrl). With *Hide as soon as you start typing* off, that includes holding Shift to type capitals.

<p align="center"><img src="assets/settings/switcher.gif" alt="Win+Space with each Windows' own switcher option, then a desktop without a text cursor: Windows' switcher in the corner, or this panel at the mouse pointer" width="760"><br><sub><i>Windows' own language switcher</i> (Win+Space in a text field), then the two no-cursor options on the desktop. Tags mark which panel is Windows' and which is this mod's.</sub></p>

<p align="center"><img src="assets/settings/mouse.gif" alt="With the mouse passing through, a click lands on the Send button under the panel; with it off, the click stops at the panel, which stays open while the pointer is on it; with clicking on, the click selects Ukrainian" width="760"><br><sub><i>Let the mouse pass through the panel</i> on and off, then <i>Click a language to switch to it</i>.</sub></p>

*Show only the new language* is shown under [Styles](#styles), *Hide as soon as you start typing* under [Timing and animation](#timing-and-animation).

### When there is no text cursor

Games, full-screen apps, the desktop and windows without a text field have no cursor to point at.

| Setting | Default | What it does |
|---|---|---|
| If there's no text cursor, keep Windows' usual behavior | On | Only matters when *Windows' own language switcher* is *Hide it*. On: Windows' own switcher appears in its usual place for Win+Space or Alt held + Shift, and a quick Alt+Shift shows nothing. Off: nothing is shown at all, so Win+Space gives no visual feedback on the desktop or in apps without a cursor. |
| If there's no text cursor, show this panel at the mouse pointer | Off | The panel opens at the mouse pointer instead. Takes priority over the setting above. |

Both are at the end of the animation above, under [Behavior](#behavior).

### Finding the text cursor

| Setting | Default | What it does |
|---|---|---|
| Use UI Automation to find the text cursor | On | Needed for modern apps (Settings, Microsoft Store apps, WinUI, WPF). It can make Chromium-based apps turn on their accessibility support, which costs a little memory; turn it off if you don't need it. |
| Remember the text cursor position in each window | Off | For apps that hide their cursor right after you switch to them until you click or type, such as Telegram and other apps built with Qt. The panel goes where the cursor last was in that window, as long as the window hasn't moved or been resized. |

<p align="center"><img src="assets/settings/cursor.gif" alt="The Settings search box: with UI Automation the panel opens at the cursor, without it Windows' own switcher opens in the corner. Then Alt+Tab to a chat app and Alt+Shift: no panel, and with the remember setting on the panel opens above the message box" width="760"><br><sub><i>Use UI Automation to find the text cursor</i> on and off in the Settings app, then <i>Remember the text cursor position in each window</i> off and on, right after Alt+Tab to a chat app.</sub></p>

### Placement

| Setting | Default | What it does |
|---|---|---|
| Placement relative to the text cursor | Below | Below, above, right or left of the cursor. Flips to the other side automatically when there is no room on screen. |
| Horizontal offset (px) | 0 | Below or above: shifts the panel sideways (negative = left). Right or left: extra distance from the cursor. |
| Vertical offset (px) | 4 | Below or above: extra distance from the cursor. Right or left: shifts the panel up or down. |

<p align="center"><img src="assets/settings/placement.gif" alt="The panel appearing below, above, right and left of the cursor, the vertical offset growing the gap, the horizontal offset moving the panel sideways, then the panel flipping above when the cursor is at the bottom edge" width="760"><br><sub>Each placement, <i>Vertical offset</i> growing the gap to the cursor, <i>Horizontal offset</i> moving the panel sideways, and the automatic flip when there is no room (entries shown on one line here).</sub></p>

### Timing and animation

| Setting | Default | What it does |
|---|---|---|
| Delay before appearing (ms) | 0 | Waits this long before showing the panel. A panel already on screen updates at once. |
| Show while the language hotkey is held, after (ms) | 100 | Holding Alt+Shift (or Ctrl+Shift) this long shows the panel with the current language; a quicker tap shows it when the language changes. Lower = earlier, but shortcuts like Shift+Alt+F can flash it briefly. |
| Time visible after the keys are released (ms) | 300 | About how long the panel stays after you let go of the keys. For switches not made with the keyboard it counts from when the panel appears. Hovering it keeps it open if *Let the mouse pass through the panel* is off. |
| Animation | Fade and slide | Fade and slide, fade and zoom, fade, or none. |
| Appear animation duration (ms) | 80 | Length of the appear animation (fade plus slide or zoom). |
| Disappear animation duration (ms) | 220 | Length of the disappear animation. |
| Slide distance (px) | 8 | How far the panel slides in. |

<p align="center"><img src="assets/settings/delays.gif" alt="A quick Alt+Shift with no delay and with a 600 ms delay, then Alt+Shift held: the panel with the current language appears after 100 ms, then after 700 ms, and moves to the new language on release" width="760"><br><sub><i>Delay before appearing</i> after a quick tap, then <i>Show while the language hotkey is held, after</i>. The bars are only for illustration, and the panel stays 800 ms here.</sub></p>

<p align="center"><img src="assets/settings/timing.gif" alt="Alt and Shift keys pressed; the panel stays 300 ms, then 1500 ms, then disappears as soon as a letter is typed" width="760"><br><sub><i>Time visible after the keys are released</i> and <i>Hide as soon as you start typing</i>. The timer bar is only for illustration.</sub></p>

<p align="center"><img src="assets/settings/animation.gif" alt="Four mini editors showing fade and slide, fade and zoom, fade, and no animation side by side" width="760"><br><sub>The four <i>Animation</i> styles, slowed down 2× and with the slide distance doubled so the motion is easy to see.</sub></p>

<p align="center"><img src="assets/settings/motion.gif" alt="Two mini editors side by side, the default on the left: appearing in 80 and 400 ms, disappearing in 220 and 900 ms, sliding in from 8 and 40 px" width="760"><br><sub><i>Appear animation duration</i>, <i>Disappear animation duration</i> and <i>Slide distance</i>, the default next to a bigger value, at normal speed. For the slide distance both panels appear in 400 ms.</sub></p>

### Look

| Setting | Default | What it does |
|---|---|---|
| List direction | Vertical | Vertical list or a horizontal row. List mode only. |
| Reverse language order | Off | Languages are listed in the order of your Windows language list; this flips it. List mode only. |
| Size (%) | 100 | 50 to 400. |
| Opacity (%) | 97 | Opacity of the panel background, 10 to 100. Text stays fully opaque. |
| Corner radius (px) | 8 | 0 gives square corners. |
| Drop shadow | On | A soft shadow around the panel. |
| Theme | Follow Windows | Follow Windows, dark or light. |
| Accent color | empty | Color of the selection mark (list mode only), written exactly as `#RRGGBB` (for example `#FF8800`). Empty, or anything not in exactly that form, uses your Windows accent color. |
| Font | Segoe UI Variable Text | Any installed font name. |

*List direction* and *Reverse language order* are shown under [Styles](#styles).

<p align="center"><img src="assets/settings/shape.gif" alt="Sliders for size, corner radius and opacity moving while the panel morphs, then the drop shadow switching off and on" width="760"><br><sub><i>Size</i>, <i>Corner radius</i>, <i>Opacity</i> (text behind shows through) and <i>Drop shadow</i>.</sub></p>

<p align="center"><img src="assets/settings/theme.gif" alt="The panel and editor switching from light to dark theme, then the selection mark changing through orange, pink and green accent colors, then the panel in Georgia and Cascadia Mono" width="760"><br><sub><i>Theme</i>, <i>Accent color</i> and <i>Font</i> (shown at 125% size).</sub></p>

### What each entry shows

| Setting | Default | What it does |
|---|---|---|
| Show language code (ENG, УКР) | On | The three-letter code, the same one the taskbar shows. |
| Show language name (English (United States)) | On | Turn off the name and the layout to get compact boxes with only the code. |
| Show keyboard layout (US) | On | The layout name under the language name. |
| Language names in their own language | Off | Shows each name in its own language, for example Українська instead of Ukrainian. |

If all three parts are turned off, the code is shown anyway.

<p align="center"><img src="assets/settings/parts.gif" alt="Toggle switches for language code, name, keyboard layout and native names turning on and off while the panel content changes to match" width="760"><br><sub>Turning the parts of each entry on and off, down to compact codes only.</sub></p>

### Spacing

| Setting | Default | What it does |
|---|---|---|
| Panel padding (px) | 4 | Space between the panel edge and the language boxes. |
| Box padding, left and right (px) | 16 | Space inside each language box, left and right. |
| Box padding, top and bottom (px) | 8 | Space inside each language box, above and below the text. |
| Gap between the code and the name (px) | 12 | |
| Space between language boxes (px) | 2 | |

Spacing values are limited to 0–64. They are drawn inside the panel, so they also grow with *Size (%)*.

<p align="center"><img src="assets/settings/spacing.gif" alt="Pink measurement bands showing panel padding, box padding, the code-name gap and the space between boxes growing and shrinking" width="760"><br><sub>Each spacing setting, highlighted while it changes (shown at 135% size).</sub></p>

## Where it works

The mod looks for the text cursor in several ways, one after another, so it covers almost every kind of app.

| App | How the cursor is found | Tested |
|---|---|---|
| Classic Windows apps (Notepad, WordPad-style editors, dialogs) | Standard Windows caret | Notepad |
| Chrome, Edge, Firefox, Electron apps (VS Code, Discord, Slack…) | Accessibility caret | Edge web pages and address bar |
| Settings, Microsoft Store apps, WinUI and WPF apps | UI Automation | Settings search box |
| Taskbar Search and the Start menu | Accessibility caret or UI Automation; the panel is moved into a higher window layer so it isn't hidden behind them | Both |
| Telegram and other Qt apps | Standard Windows caret (plus the *remember* setting right after Alt+Tab) | Telegram |
| Zed | Reads the position Zed reports to the keyboard input system. Needs `Zed.exe` added to the mod's process list, see below | Zed |

Some apps draw their own cursor and report it nowhere Windows can see; the mod can only find it from inside the app. Zed is one of them. To add such an app (64-bit apps only): open the mod in Windhawk, go to the **Advanced** tab, add the app's file name (`Zed.exe`, or for example `wezterm-gui.exe`) to the **Custom process inclusion list**, click **Save** and restart the app. Zed is tested; whether another app reports its cursor the same way has to be tried.

## Requirements

- **Windows 11.** Developed and tested on builds 26200 (25H2) and 26300 (Insider). Older Windows 11 versions (22H2, 23H2, 24H2) have not been tested. Windows 10 is not supported: it is untested, and the default font (Segoe UI Variable) doesn't exist there, so text falls back to another font. Hiding Windows' own Win+Space switcher relies on how Windows positions it; if on your system it still shows up in the corner next to this panel, set *Windows' own language switcher* to *Show it too, where Windows puts it*.
- **Windhawk 1.7.3 or newer.**
- Tested with English, Ukrainian, Russian, Greek and Japanese (switching and display; typing through the Japanese IME not tested), at 100% and 150% display scaling, and on a multi-monitor setup (the panel follows the scaling of the monitor the cursor is on).

## Troubleshooting

**The panel doesn't appear in some app.** That app doesn't expose its text cursor, so the mod falls back to Windows' usual behavior. Turn on *If there's no text cursor, show this panel at the mouse pointer* to always get the panel. If the app hides its cursor only right after you switch to it, try *Remember the text cursor position in each window*.

**I want Windows' own switcher back.** Set *Windows' own language switcher* to *Show it too, where Windows puts it*.

**The panel covers what I'm typing.** Change *Placement relative to the text cursor* or increase *Vertical offset*.

**It disappears too fast / stays too long.** Change *Time visible after the keys are released*. Turn off *Hide as soon as you start typing* if you want it to stay for the full time.

## Known limitations

- After a page navigation, Chromium-based browsers sometimes report the old cursor position for a moment, so the panel can open where the cursor used to be.
- Apps running as administrator may not let the mod read their cursor, and then you get the no-cursor behavior. This has not been tested.
- Showing the panel above Search and Start relies on an undocumented Windows function. If a Windows update changes it, the panel opens behind them again; everything else keeps working.
- Games and full-screen apps get no special handling; they usually have no text cursor, so the no-cursor settings apply.

## How it works

The mod runs inside Windows Explorer. It notices a language change by watching the keyboard layout of the focused window (and the Alt+Shift / Ctrl+Shift keys themselves, so it can look for the change right after you let go), finds the text cursor, and draws its own small window there with Direct2D. Windows' own switcher is moved off screen when hidden; the mod reads its selection through UI Automation so the panel can mirror it. In apps added to its process list (Zed) it additionally hooks the two functions Zed uses to tell the input system where the cursor is.

It does not use the network and never records or sends what you type. To spot the language hotkey and the start of typing, it checks which keys are down (not what they type) about 20 times a second, and 100 times a second while the language hotkey is held.

## License

[MIT](LICENSE)
