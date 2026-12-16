# Press the chip's button when asked. Finds the bridge's hidraw node, send CTAPHID INIT then U2F VERSION, print replies.
import glob, os, sys
dev = next((d for d in glob.glob('/sys/class/hidraw/*') if 'mitid-ble-bridge' in open(d + '/device/uevent').read()), None)
if not dev:
    sys.exit('no virtual key found: is the service running? (systemctl status mitid-ble-bridge)')
path = '/dev/' + os.path.basename(dev); print('device', path, oct(os.stat(path).st_mode), os.access(path, os.R_OK | os.W_OK))
fd = os.open(path, os.O_RDWR)
def tx(cid, cmd, data):
    os.write(fd, b'\0' + (cid + bytes([cmd, 0, len(data)]) + data).ljust(64, b'\0'))
    r = os.read(fd, 64)
    while r[4] == 0xBB: r = os.read(fd, 64)  # keepalives while the chip works
    n = r[5] << 8 | r[6]; body = r[7:7 + n]
    while len(body) < n: body += os.read(fd, 64)[5:5 + n - len(body)]
    return r[4], body
cmd, b = tx(b'\xff' * 4, 0x86, b'12345678'); print('INIT', hex(cmd), b.hex()); cid = b[8:12]
print('VERSION', tx(cid, 0x83, bytes.fromhex('00030000000000')))
