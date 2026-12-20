"""Opens every screen and presses the main buttons (needs a display). Run: python tests/gui_smoke.py"""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from unittest import mock
from modules import config, database
tmp = tempfile.mkdtemp(); config.set_data_root(tmp); database.init_db()
from gui import widgets
from gui.app import App, SCREENS
for n in ("showinfo", "showwarning", "showerror"):
    setattr(widgets.messagebox, n, mock.Mock())
widgets.messagebox.askyesno = mock.Mock(return_value=True)
app = App()
def wait():
    import time; t = time.time()
    while app.busy and time.time() - t < 60:
        app.update(); time.sleep(0.02)
    app.update()
for key, _, _ in SCREENS:
    app.show(key); app.update()
sample = str(config.SAMPLE_DIR / "sample_document.txt")
s = app.screens
s["home"].demo(); wait()
app.show("tamper"); s["tamper"].scan(); wait()
assert "TAMPERING" in s["tamper"].banner.cget("text"), s["tamper"].banner.cget("text")
s["tamper"].table.tree.selection_set(s["tamper"].table.tree.get_children()[0])
s["tamper"].show_changes(); wait(); assert "UNAUTHORISED" in s["tamper"].details.get()
s["tamper"].restore(); wait(); assert "VERIFIED" in s["tamper"].banner.cget("text")
s["hash"].path.var.set(sample); s["hash"].generate(); wait(); assert len(s["hash"].result.get()) == 64
s["hash"].expected.var.set(s["hash"].result.get()); s["hash"].compare(); wait()
assert "MATCH" in s["hash"].banner.cget("text")
d = Path(tmp)
s["hmac"].file.var.set(sample); s["hmac"].output.var.set(str(d/"x.hmac")); s["hmac"].generate(); wait()
s["hmac"].check_file.var.set(sample); s["hmac"].tag_file.var.set(str(d/"x.hmac")); s["hmac"].verify(); wait()
assert "AUTHENTIC" in s["hmac"].banner.cget("text") and "NOT" not in s["hmac"].banner.cget("text")
e = s["encryption"]; e.plain.var.set(sample); e.enc_out.var.set(str(d/"s.enc"))
e.password.var.set("password123"); e.confirm_password.var.set("password123"); e.encrypt(); wait()
e.dec_out.var.set(str(d/"s.out")); e.dec_password.var.set("password123"); e.decrypt(); wait()
assert (d/"s.out").read_bytes() == Path(sample).read_bytes()
g = s["signatures"]; g.name.var.set("t"); g.new_pass.var.set("passphrase1"); g.new_pass2.var.set("passphrase1")
g.generate(); wait()
g.file.var.set(sample); g.passphrase.var.set("passphrase1"); g.signature.var.set(str(d/"s.sig")); g.sign(); wait()
g.verify(); wait(); assert "VALID" in g.banner.cget("text") and "INVALID" not in g.banner.cget("text")
v = s["versions"]; v.path.var.set(str(d/"s.out")); v.save(); wait(); assert "Version 1" in v.banner.cget("text")
t = s["transfer"]; t.path.var.set(sample); t.send(); wait(); assert "complete" in t.banner.cget("text")
t.attack.set(True); t.send(); wait(); assert t.banner.kind == "error"
app.show("logs"); s["logs"].verify(); wait(); assert s["logs"].banner.kind == "success"
app.show("reports"); s["reports"].generate(); wait(); assert s["reports"].banner.kind == "success"
app.show("home"); app.update()
if len(sys.argv) > 1: 
    import subprocess; subprocess.run(["import", "-window", "root", sys.argv[1]])
print("GUI smoke test passed")
app.destroy()
