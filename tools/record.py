"""Records real footage of the mod in the test VM for the README GIFs (tools/make-demo-gifs.py cuts it).

One process sends the keys and stamps the frames, so the key labels drawn later match the picture:
the guest's own clock drifts and VirtualBox's recorder can't be restarted.
    python tools/record.py setup            # languages, 150% scaling, plain wallpaper, mod settings (once)
    python tools/record.py hero default search start edge settings [...]
-> vm-share/rec/<scene>.mkv (lossless) + <scene>.json (frame times, keys; seconds)
"""
import json, os, re, subprocess, sys, threading, time, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, 'vm-share', 'rec')
VM = 'win11-langbar-fast'
VBOX = r'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
W, H = 1600, 900
MOD = 'local@inline-language-switcher'
CLI = r"& 'C:\Program Files\Windhawk\windhawk-cli.exe'"

def guest(code, timeout=120):
    """Runs PowerShell on the VM's desktop through tools/vm-agent.ps1 (same protocol as vm.ps1 run)."""
    i = uuid.uuid4().hex
    box = os.path.join(ROOT, 'vm-share')
    tmp, out = os.path.join(box, 'inbox', i + '.tmp'), os.path.join(box, 'outbox', i + '.txt')
    with open(tmp, 'w', encoding='utf-8-sig') as f: f.write(code)
    os.rename(tmp, tmp[:-4] + '.ps1')
    end = time.time() + timeout
    while not os.path.exists(out):
        if time.time() > end: raise TimeoutError(code[:80])
        time.sleep(0.1)
    time.sleep(0.05)
    with open(out, encoding='utf-8-sig', errors='replace') as f: s = f.read().strip()
    os.remove(out)
    return s

# ---- keys (US scancodes: what is typed depends on the guest's current layout, as on a real keyboard)
SC = {c: 0x02 + i for i, c in enumerate('1234567890-=')}
SC.update({c: 0x10 + i for i, c in enumerate("qwertyuiop[]")})
SC.update({c: 0x1e + i for i, c in enumerate("asdfghjkl;'")})
SC.update({c: 0x2c + i for i, c in enumerate("zxcvbnm,./")})
SC.update({' ': 0x39, '\b': 0x0e, '\n': 0x1c})
SHIFT_DN, SHIFT_UP, ALT_DN, ALT_UP = '2a', 'aa', '38', 'b8'
keylog = []
def scan(codes): subprocess.run([VBOX, 'controlvm', VM, 'keyboardputscancode', *codes.split()], check=True, capture_output=True)
def press(label, codes): keylog.append([time.time(), label, 1]); scan(codes)
def release(label, codes): scan(codes); keylog.append([time.time(), label, 0])
def typ(text, gap=0.07):
    """types physical keys; an upper-case letter is typed with Shift"""
    for c in text:
        k = SC[c.lower()]
        dn, up = f'{k:02x}', f'{k | 0x80:02x}'
        name = {' ': 'Space', '\b': 'Backspace', '\n': 'Enter'}.get(c, c.upper())
        keylog.append([time.time(), name, 1])
        scan(f'{SHIFT_DN} {dn} {up} {SHIFT_UP}' if c.isupper() else f'{dn} {up}')
        keylog.append([time.time(), name, 0])
        time.sleep(gap)
def switch(hold=0.0):
    press('Alt+Shift', f'{ALT_DN} {SHIFT_DN}'); time.sleep(hold); release('Alt+Shift', f'{SHIFT_UP} {ALT_UP}')
def winspace(times=2, gap=0.7):
    press('Win', 'e0 5b'); time.sleep(0.15)
    for _ in range(times): press('Space', '39 b9'); time.sleep(gap); keylog.append([time.time(), 'Space', 0])
    release('Win', 'e0 db')

class Recording:
    def __init__(self, name): self.name = name
    def __enter__(self):
        keylog.clear()
        title = [l for l in subprocess.run(['powershell', '-NoProfile', '-Command', '(Get-Process VirtualBoxVM).MainWindowTitle'],
                                           capture_output=True, text=True).stdout.splitlines() if VM in l][0].strip()
        self.src = subprocess.Popen(['ffmpeg', '-v', 'error', '-f', 'gdigrab', '-draw_mouse', '0', '-framerate', '30', '-i', 'title=' + title,
                                     '-vf', f'crop={W}:{H}:0:33', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, stdin=subprocess.PIPE)
        self.dst = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                                     '-c:v', 'libx264rgb', '-preset', 'ultrafast', '-qp', '0', os.path.join(REC, self.name + '.mkv')], stdin=subprocess.PIPE)
        self.times, self.on = [], True
        def pump():
            while self.on:
                b = self.src.stdout.read(W * H * 3)
                if len(b) < W * H * 3: break
                self.times.append(time.time()); self.dst.stdin.write(b)
        self.t = threading.Thread(target=pump); self.t.start()
        while len(self.times) < 10: time.sleep(0.05)
        return self
    def __exit__(self, *a):
        time.sleep(0.3); self.on = False; self.t.join(); self.src.kill(); self.dst.stdin.close(); self.dst.wait()
        t0 = self.times[0]
        json.dump(dict(frames=[round(t - t0, 3) for t in self.times], keys=[[round(t - t0, 3), l, d] for t, l, d in keylog]),
                  open(os.path.join(REC, self.name + '.json'), 'w'))
        print(self.name, len(self.times), 'frames', round(self.times[-1] - t0, 1), 's')

# ---- guest state
WIN = '''Add-Type -Name W -Namespace U -MemberDefinition '[DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h,int x,int y,int w,int ht,bool r); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y); [DllImport("user32.dll")] public static extern void mouse_event(int f, int x, int y, int d, int e); [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern IntPtr LoadKeyboardLayout(string id, uint f); [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr c);'
[U.W]::SetThreadDpiAwarenessContext([IntPtr](-4)) | Out-Null      # else every coordinate is scaled by 1.5
function Click($x,$y){ [U.W]::SetCursorPos($x,$y)|Out-Null; Start-Sleep -Milliseconds 60; [U.W]::mouse_event(2,0,0,0,0); [U.W]::mouse_event(4,0,0,0,0); Start-Sleep -Milliseconds 250; [U.W]::SetCursorPos(1598,300)|Out-Null }
function English { [U.W]::PostMessage([U.W]::GetForegroundWindow(), 0x50, [IntPtr]::Zero, [U.W]::LoadKeyboardLayout('00000409', 1)) | Out-Null; Start-Sleep -Milliseconds 700 }
'''
CLOSE = "Get-Process notepad,msedge,SystemSettings,windhawk-ui,olk,OneDrive,WinStore.App,FileCoAuth -EA 0 | Stop-Process -Force; (New-Object -ComObject Shell.Application).MinimizeAll(); Start-Sleep -Milliseconds 700;"

def settings(s): return guest(f"{CLI} mod settings set {MOD} {s} 2>&1 | % {{ \"$_\" }}")
def mod(on): return guest(f"{CLI} mod {'enable' if on else 'disable'} {MOD} 2>&1 | % {{ \"$_\" }}; Start-Sleep 2")

def setup():
    from PIL import Image
    import numpy as np
    y, x = np.mgrid[0:H, 0:W]; p = ((x / W + y / H) / 2)[..., None]
    a, b = np.array([0xCF, 0xDD, 0xF2]), np.array([0xEB, 0xD9, 0xEE])
    Image.fromarray((a + (b - a) * p).round().astype('uint8')).save(os.path.join(ROOT, 'vm-share', 'wall.png'))
    print(guest(r'''
$l = New-WinUserLanguageList 'en-US'; $l.Add('uk'); $l.Add('el')
$l | % { if ($_.LanguageTag -eq 'uk') { $_.InputMethodTips.Clear(); $_.InputMethodTips.Add('0422:00020422') } }
Set-WinUserLanguageList $l -Force
Copy-Item \\VBoxSvr\project\vm-share\wall.png C:\Users\Public\wall.png -Force
Add-Type -Name S -Namespace P -MemberDefinition '[DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern bool SystemParametersInfo(uint a, uint b, string c, uint d);'
[P.S]::SystemParametersInfo(20, 0, 'C:\Users\Public\wall.png', 3) | Out-Null
[P.S]::SystemParametersInfo(0x9F, 2, $null, 1) | Out-Null      # 150% scaling, live
$k = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced'
if ((Get-ItemProperty $k).HideIcons -ne 1) { Set-ItemProperty $k HideIcons 1; Stop-Process -Name explorer -Force; Start-Sleep 8 }
'langs: ' + ((Get-WinUserLanguageList).LanguageTag -join ',')
''', 180))
    print(settings('nativeNames=1 holdDelay=100 hideDelay=700 windowsSwitcher=hide clickThrough=1'))

def notepad(x=230, y=70, w=1140, h=640, zoom=4):
    guest(WIN + CLOSE + f'''
Start-Process notepad; $i=0; while ($i++ -lt 40 -and -not ($p=@(Get-Process notepad -EA 0 | ? MainWindowHandle -ne 0)[0])) {{ Start-Sleep -Milliseconds 250 }}
Start-Sleep 2; [U.W]::MoveWindow($p.MainWindowHandle,{x},{y},{w},{h},$true)|Out-Null; Start-Sleep 1; Click {x + w // 2} {y + h // 2}; English''')
    scan('1d 1e 9e 9d 0e 8e'); scan('1d 0b 8b 9d'); time.sleep(0.3)      # clear, zoom 100%
    for _ in range(zoom): scan('1d 0d 8d 9d'); time.sleep(0.12)          # Ctrl++
    time.sleep(1.5)

# ---- scenes
def hero():
    mod(True); notepad()
    with Recording('hero'):
        time.sleep(0.6); typ('Hello '); time.sleep(0.35)
        switch(); time.sleep(0.95); typ('ghbdsn '); time.sleep(0.35)      # привіт
        switch(); time.sleep(0.95); typ('geia '); time.sleep(0.35)        # γεια
        switch(); time.sleep(0.95); typ('world'); time.sleep(1.6)

def default():
    """Windows without the mod, then with it: same window, same keys."""
    for name, on in (('default', False), ('withmod', True)):
        mod(on); notepad()
        with Recording(name):
            time.sleep(0.4); typ('Hello '); time.sleep(0.5); winspace(1, 3.0); time.sleep(1.2); typ('ghbdsn'); time.sleep(1.2)
    mod(True)

def search():
    mod(True); guest(WIN + CLOSE + 'Set-Service WSearch -StartupType Manual; Start-Service WSearch; Start-Sleep 5; Click 470 865; Start-Sleep 3')   # no "indexing is off" banner
    with Recording('search'):
        time.sleep(0.5); switch(); time.sleep(1.3); switch(); time.sleep(1.4)
    scan('01 81'); time.sleep(0.4); scan('01 81')

def start():
    mod(True); guest(WIN + CLOSE + 'English')
    with Recording('start'):
        time.sleep(0.4); scan('e0 5b e0 db'); time.sleep(2.2); switch(); time.sleep(1.3); switch(); time.sleep(1.4)
    scan('01 81')

def edge():
    mod(True)
    guest(WIN + CLOSE + r'''Start-Process msedge '--no-first-run --disable-session-crashed-bubble --hide-crash-restore-bubble --user-data-dir=C:\Users\Public\edgedemo --new-window file://VBoxSvr/project/vm-share/chat.html'; Start-Sleep 9
$h=(Get-Process msedge | ? MainWindowHandle -ne 0)[0].MainWindowHandle; [U.W]::MoveWindow($h,230,40,1140,760,$true)|Out-Null; Start-Sleep 1; Click 700 660; English''')
    with Recording('edge'):
        time.sleep(0.5); typ('Great, '); time.sleep(0.3); switch(); time.sleep(1.2); typ("lj pecnhsxs"); time.sleep(1.2)

def settings_app():
    mod(True)
    pos = guest(WIN + CLOSE + r'''Start-Process ms-settings:regionlanguage; Start-Sleep 7; Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$h=[U.W]::GetForegroundWindow(); [U.W]::MoveWindow($h,30,40,1540,760,$true)|Out-Null; Start-Sleep 1
$c=New-Object Windows.Automation.PropertyCondition([Windows.Automation.AutomationElement]::ControlTypeProperty,[Windows.Automation.ControlType]::Edit)
$b=[Windows.Automation.AutomationElement]::FromHandle($h).FindFirst('Descendants',$c).Current.BoundingRectangle; "POS $([int]($b.X+$b.Width/2)) $([int]($b.Y+$b.Height/2))"''')
    x, y = re.search(r'POS (\d+) (\d+)', pos).groups()
    guest(WIN + f'Click {x} {y}; English')
    with Recording('settings'):
        time.sleep(0.5); switch(); time.sleep(1.3); switch(); time.sleep(1.4)
    guest(CLOSE)

if __name__ == '__main__':
    os.makedirs(REC, exist_ok=True)
    for n in sys.argv[1:]: {'setup': setup, 'hero': hero, 'default': default, 'search': search, 'start': start, 'edge': edge, 'settings': settings_app}[n]()
