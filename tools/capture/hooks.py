"""GPL-2.0-or-later (part of dosbox-lierobee.patch, see README.md).

Writes lieroBee's hooks into a copy of DOSBox 0.74-3's source (Debian dosbox_0.74-3-5), run inside the build
container; the resulting diff is kept as dosbox-lierobee.patch. Each edit must find its anchor exactly once."""
import sys

root = sys.argv[1]


def edit(path, old, new, count=1, last=False):
    p = f"{root}/{path}"
    text = open(p, encoding="latin-1").read()
    if text.count(old) < 1 or (not last and text.count(old) != count):
        sys.exit(f"{path}: anchor found {text.count(old)} times: {old!r}")
    if last:
        i = text.rindex(old)
        text = text[:i] + new + text[i + len(old):]
    else:
        text = text.replace(old, new)
    open(p, "w", encoding="latin-1").write(text)


V = "src/hardware/vga_draw.cpp"
edit(V, '#include "vga.h"\n', '#include "vga.h"\n\nstatic void LIEROBEE_Line(Bitu line, const Bit8u *data);\n'
     'static void LIEROBEE_FrameStart(void);\nstatic void LIEROBEE_FrameDone(void);\n')
edit(V, "\t\tBit8u * data=VGA_DrawLine( vga.draw.address, vga.draw.address_line );\n",
     "\t\tBit8u * data=VGA_DrawLine( vga.draw.address, vga.draw.address_line );\n"
     "\t\tLIEROBEE_Line(vga.draw.lines_done, data);\n")
edit(V, "#ifdef VGA_KEEP_CHANGES\n\t\tVGA_ChangesEnd();\n#endif\n\t\tRENDER_EndUpdate(false);\n",
     "#ifdef VGA_KEEP_CHANGES\n\t\tVGA_ChangesEnd();\n#endif\n\t\tLIEROBEE_FrameDone();\n\t\tRENDER_EndUpdate(false);\n")
edit(V, "\tvga.draw.delay.framestart = PIC_FullIndex();\n",
     "\tvga.draw.delay.framestart = PIC_FullIndex();\n\tLIEROBEE_FrameStart();\n")
open(f"{root}/{V}", "a", encoding="latin-1").write('\n#include "lierobee_capture.h"\n')

edit("src/hardware/keyboard.cpp", "void KEYBOARD_AddKey(KBD_KEYS keytype,bool pressed) {",
     "void KEYBOARD_AddRaw(Bit8u code) {\n\tKEYBOARD_AddBuffer(code);\n}\n\n"
     "void KEYBOARD_AddKey(KBD_KEYS keytype,bool pressed) {")

edit("src/dos/dos.cpp", "\t\tcurtime = time (NULL);loctime = localtime (&curtime);\n",
     "\t\tcurtime = LIEROBEE_Time();loctime = localtime (&curtime);\n")
edit("src/dos/dos.cpp", '#include "dos_inc.h"\n', '#include "dos_inc.h"\n\ntime_t LIEROBEE_Time(void);\n')

edit("src/hardware/cmos.cpp", "\tcurtime = time (NULL);\n", "\tcurtime = LIEROBEE_Time();\n")
edit("src/hardware/cmos.cpp", '#include "pic.h"\n', '#include "pic.h"\n\ntime_t LIEROBEE_Time(void);\n')

edit("src/dosbox.cpp", "\tticksLocked = false;\n", "\tticksLocked = false;\n\tif (LIEROBEE_Active()) ticksLocked = true;\n", last=True)
edit("src/dosbox.cpp", "bool ticksLocked;\n", "bool ticksLocked;\nint LIEROBEE_Active(void);\n")
print("hooks written")
