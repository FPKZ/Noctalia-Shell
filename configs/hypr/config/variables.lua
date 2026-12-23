-- Hyprland default apps

TERMINAL     = "kitty"
FILE_MANAGER = "env XDG_CURRENT_DESKTOP=KDE QT_QPA_PLATFORMTHEME=kde dolphin"
BROWSER      = "firefox"
EDITOR       = "gnome-text-editor --new-window"
CALCULATOR   = "gnome-calculator"

-- Monitors (detecção dinâmica via sysfs /sys/class/drm, sem bloquear o IPC)
local function detect_monitors()
    local list = {}
    local handle = io.popen("grep -l '^connected$' /sys/class/drm/card*-*/status 2>/dev/null | sort")
    if handle then
        for line in handle:lines() do
            local name = line:match("/sys/class/drm/card%d+%-(.-)/status$")
            if name and name ~= "" then
                table.insert(list, name)
            end
        end
        handle:close()
    end
    return list
end

local _monitors = detect_monitors()
MONITOR1 = _monitors[1] or "HDMI-A-1"
MONITOR2 = _monitors[2] or ""
MONITOR3 = _monitors[3] or ""
PRIMARY_MONITOR = MONITOR1

-- Workspaces
NUM_WPM = 10 -- Number of workspaces per monitor (Max 10)
