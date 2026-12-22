# Signed updates
update.py puts a new version on the screen computer, and through it on the main controller, only if the owner's key signed it. Tested on a PC with real keys, the real screen server and the unchanged controller program behind a simulated USB cable: check_update.py, 22 checks, all pass. **Loading a real controller was never tried.**

**What it refuses:** a file signed with another key, one changed byte, one file too many, half a download, an older or equal version, any update while the machine is at work, and a controller program while nobody can see whether the machine rests. If the new version does not come up, the old screen program returns by itself. The screen code, the diary and the key live in a folder of their own that no update touches.

## Once: the key
1. On a computer that stays away from the machine: `python3 update.py newkey KEYDIR`. The openssl program asks for a password of your own choice, twice.
2. Copy only update_key.pem to the screen computer, into /opt/ndm3/data. Keep secret_key.pem and a second copy of it in two safe places. Without it no update can be made, and whoever has it with its password can make one.

No key comes with this project, and none may ever be put in it.

## Once: the screen computer
Linux with Python 3 and openssl. As its administrator:
1. Make a user ndm3 in the group dialout, and the folders /opt/ndm3/data and /opt/ndm3/versions. Only data belongs to that user; the rest belongs to the administrator, so the screen program cannot change itself.
2. Copy ndm3.service to /etc/systemd/system and write the name of the controller's USB port into it.
3. Install the first version like any update, then `systemctl enable --now ndm3`.

For controller programs the tool uses arduino-cli with the Opta package, which must be on that computer too.

## Each update
1. On the computer with the key: raise PROGRAM in ../firmware/machine.h if the controller's program changed, build it, then `python3 update.py pack KEYDIR 3.10.0 ndm3-3.10.0.ndm3 --main main.bin`. Leave --main out if only the screen changed. For a machine with our own controller PLC-1 give `--plc1` and its plc1.elf instead of, or beside, --main.
2. Carry the file to the screen computer and look at it: `python3 update.py check FILE`.
3. When the machine waits: `python3 update.py install FILE`, with `--port` and the name of the USB port if a controller program is in it. For PLC-1 add `--board plc1`; the tool then uses picotool, which must be on that computer. During loading all outputs are off. Afterwards the tool asks the controller for its program number.
4. `python3 update.py back` returns the screen program to the version before.

## Limits
- The bought controller loads whatever comes through its USB socket. The signature guards the usual way, not a person with a laptop at the open control box. Our own controller PLC-1 can also refuse unsigned programs in its processor, once its owner has burned a key into it. The steps are in ../firmware/plc1/README.md; nobody has tried them.
- The safety controller has no permanent cable to the screen computer. Its program can travel in the same signed file, and is then loaded by hand.
- The programs of our own small boards are loaded on the bench (../boards/chip). They change rarely and have no update path in the machine.
