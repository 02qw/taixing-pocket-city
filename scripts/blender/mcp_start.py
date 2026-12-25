import bpy, addon_utils, time, os, sys
LOG = r"C:\Users\shee_\OneDrive\Desktop\AdobeAI\家乡文创和AI\scripts\blender\mcp_start.log"
def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
log("startup script running")
try:
    addon_utils.enable("blender_mcp", default_set=True, persistent=True)
    log("addon enabled")
except Exception as e:
    log(f"enable error: {e}")

def start_server():
    try:
        r = bpy.ops.blendermcp.start_server()
        log(f"start_server result: {r}")
    except Exception as e:
        log(f"start_server error: {e}")
    return None

bpy.app.timers.register(start_server, first_interval=1.5)
log("startup script done")
