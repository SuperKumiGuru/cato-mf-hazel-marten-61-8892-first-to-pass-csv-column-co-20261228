# Scan a CSV file line-by-line, toggling a quote flag on double-quote bytes and counting unquoted commas per field boundary.
import os


def count_fields(line_bytes):
    """Return the number of CSV fields for one line per the brief's scanner."""
    flag = False
    fields = 1
    for b in line_bytes:
        if b == 0x22:
            flag = not flag
        elif b == 0x2c and not flag:
            fields += 1
    return fields


def process_file():
    """Open input, process it in chunks, buffer output and write once."""
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)

    in_name = os.listdir("/input")[0]
    id_root = os.path.splitext(in_name)[0]
    out_path = os.path.join(out_dir, id_root + ".out")

    buf_size = 1 << 20  # 1 MiB read buffer
    line_start = 0
    data = bytearray()
    results = []
    with open(os.path.join("/input", in_name), "rb") as fin:
        while True:
            chunk = fin.read(buf_size)
            if not chunk:
                break
            data.extend(chunk)

            while line_start < len(data):
                nl = data.find(0x0A, line_start)
                if nl == -1:
                    # newline pending in future reads
                    break
                # Process this complete line
                fields = count_fields(data[line_start:nl])
                results.append(fields)
                line_start = nl + 1

            # After writing each line, discard consumed prefix to bound memory
            if line_start == len(data):
                data = bytearray()
                line_start = 0
            elif line_start > 0:
                # Trim only the part we already examined
                new_data = bytearray(len(data) - line_start)
                new_data[:] = data[line_start:]
                data = new_data
                line_start = 0

        if line_start < len(data):
            fields = count_fields(data[line_start:])
            results.append(fields)

    # Single write of all results — avoids I/O thrashing on huge outputs
    buf_size2 = []
    for f in results:
        if f == 0:
            buf_size2.append(b"0\n")
        else:
            digits = bytearray()
            while f > 0:
                digits.append(48 + f % 10)
                f //= 10
            for i in range(len(digits) - 1, -1, -1):
                buf_size2.append(bytes([digits[i]]))
            buf_size2.append(b"\n")

    with open(out_path, "wb") as fout:
        fout.write(b"".join(buf_size2))


def main():
    process_file()


if __name__ == "__main__":
    main()
