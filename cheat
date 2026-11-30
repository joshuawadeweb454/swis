pip install pymem
import struct
import pymem
import pymem.process


def scan_memory(pm, value, addresses=None):
    """Scans readable/writable memory regions for a 4-byte integer."""
    target_bytes = struct.pack("<i", value)
    found_addresses = []

    # If we already have a list of addresses, only re-check those (Next Scan)
    if addresses is not None:
        for addr in addresses:
            try:
                if pm.read_int(addr) == value:
                    found_addresses.append(addr)
            except pymem.exception.MemoryReadError:
                continue
        return found_addresses

    # Otherwise, scan all committed, readable/writable memory pages (First Scan)
    # 0x04 = PAGE_READWRITE, 0x1000 = MEM_COMMIT
    for mbi in pymem.memory.virtual_query_ex(pm.process_handle):
        if mbi.State == 0x1000 and mbi.Protect == 0x04:
            try:
                chunk = pm.read_bytes(mbi.BaseAddress, mbi.RegionSize)
                offset = 0
                while True:
                    idx = chunk.find(target_bytes, offset)
                    if idx == -1:
                        break
                    found_addresses.append(mbi.BaseAddress + idx)
                    offset = idx + 4  # Step by 4 bytes (32-bit integer)
            except pymem.exception.MemoryReadError:
                continue

    return found_addresses


def main():
    process_name = input("Enter process name (e.g., Tutorial-x86_64.exe): ")
    try:
        pm = pymem.Pymem(process_name)
    except pymem.exception.ProcessNotFound:
        print(f"Could not find process: {process_name}")
        return

    print(f"Attached to {process_name} (PID: {pm.process_id})")
    addresses = None

    while True:
        action = (
            input("\n[S]can for value | [W]rite new value | [Q]uit: ")
            .strip()
            .upper()
        )

        if action == "S":
            val = int(input("Enter integer value to search for: "))
            addresses = scan_memory(pm, val, addresses)
            print(f"Found {len(addresses)} matching addresses.")
            if len(addresses) <= 10:
                for addr in addresses:
                    print(f" -> {hex(addr)}")

        elif action == "W":
            if not addresses:
                print("No addresses stored. Run a scan first.")
                continue
            new_val = int(input("Enter new integer value to write: "))
            for addr in addresses:
                try:
                    pm.write_int(addr, new_val)
                    print(f"Wrote {new_val} to {hex(addr)}")
                except pymem.exception.MemoryWriteError:
                    print(f"Failed to write to {hex(addr)}")

        elif action == "Q":
            break


if __name__ == "__main__":
    main()
