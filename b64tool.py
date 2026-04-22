#!/usr/bin/env python3
"""
b64tool.py - Encode a file to Base64 (TXT) or decode it back to the original file.
"""

import argparse
import base64
import sys
from pathlib import Path


def _get_fernet(password: str):
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        sys.exit(
            "Error: The 'cryptography' library is required for password encryption.\n"
            "Please install it by running: pip install cryptography"
        )
    import hashlib
    
    key = base64.urlsafe_b64encode(hashlib.sha256(password.encode("utf-8")).digest())
    return Fernet(key)


def encode(input_path: Path, output_path: Path, password: str = None, to_stdout: bool = False, force_stdout: bool = False, input_bytes: bytes = None) -> None:
    if input_bytes is not None:
        data = input_bytes
        input_name = "<stdin>"
    else:
        data = input_path.read_bytes()
        input_name = str(input_path)
    
    if password:
        f = _get_fernet(password)
        encoded = f.encrypt(data).decode("ascii")
    else:
        encoded = base64.b64encode(data).decode("ascii")
        
    if to_stdout:
        if len(encoded) > 4000 and not force_stdout:
            sys.exit(
                f"Error: The encoded text is {len(encoded)} chars long (exceeds the 4000 chars safety limit).\n"
                f"Refusing to print to terminal to prevent overflowing the buffer.\n"
                f"Use --force to bypass this limit if you are piping the output using >"
            )
        print(encoded)
    else:
        output_path.write_text(encoded, encoding="ascii")
        print(f"Encoded  '{input_name}'  ->  '{output_path}'  ({len(encoded)} chars)")


def decode(input_path: Path, output_path: Path, password: str = None, to_stdout: bool = False, input_text: str = None) -> None:
    if input_text is not None:
        encoded = input_text.strip()
        input_name = "<stdin>"
    else:
        encoded = input_path.read_text(encoding="ascii").strip()
        input_name = str(input_path)
    
    if password:
        f = _get_fernet(password)
        try:
            data = f.decrypt(encoded.encode("ascii"))
        except Exception:
            sys.exit("Error: Incorrect password or corrupted data while decrypting the file.")
    else:
        data = base64.b64decode(encoded)
            
    if to_stdout:
        sys.stdout.buffer.write(data)
    else:
        output_path.write_bytes(data)
        print(f"Decoded  '{input_name}'  ->  '{output_path}'  ({len(data)} bytes)")


def resolve(path_str: str) -> Path:
    p = Path(path_str).expanduser().resolve()
    return p


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Encode/decode any file to/from Base64.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    sub = parser.add_subparsers(dest="command", metavar="command")
    sub.required = True

    # --- help sub-command ---
    sub.add_parser("help", aliases=["h"], help="Show basic usage examples")

    # --- encode sub-command ---
    enc = sub.add_parser("encode", help="Encode a file to a Base64 TXT file")
    enc.add_argument(
        "-i", "--input",
        required=False,
        metavar="FILE",
        help="Path to the file you want to encode (omit or use '-' to read from stdin)",
    )
    enc.add_argument(
        "-o", "--output",
        required=False,
        metavar="FILE",
        help="Destination TXT file (e.g. output/encoded.txt)",
    )
    enc.add_argument(
        "-s", "--stdout",
        action="store_true",
        help="Print encoded text directly to terminal (max 4000 chars safety limit unless forced).",
    )
    enc.add_argument(
        "--force",
        action="store_true",
        help="Bypass the --stdout character limit, useful for piping.",
    )
    enc.add_argument(
        "-p", "--password",
        required=False,
        metavar="PASSWORD",
        help="Optional. Password to encrypt the file directly using Fernet (bypasses Base64 double-encoding).",
    )

    # --- decode sub-command ---
    dec = sub.add_parser("decode", help="Decode a Base64 TXT file back to its original format")
    dec.add_argument(
        "-i", "--input",
        required=False,
        metavar="FILE",
        help="Path to the Base64 TXT file to decode (omit or use '-' to read from stdin)",
    )
    dec.add_argument(
        "-o", "--output",
        required=False,
        metavar="FILE",
        help="Destination file with the correct extension (e.g. restored.jpg)",
    )
    dec.add_argument(
        "-s", "--stdout",
        action="store_true",
        help="Write decoded binary data directly to standard output (no limit).",
    )
    dec.add_argument(
        "-p", "--password",
        required=False,
        metavar="PASSWORD",
        help="Optional. Password to decrypt the file directly from Fernet format without Base64 double-decoding.",
    )

    args = parser.parse_args()

    if args.command in ("help", "h"):
        print("Usage Examples:")
        print("  Encode:  python b64tool.py encode -i input.ext -o encoded.txt [-p password]")
        print("  Decode:  python b64tool.py decode -i encoded.txt -o restored.ext [-p password]")
        print("\nThe password (-p) is optional and provides extra encryption.")
        return

    if not args.output and not getattr(args, "stdout", False):
        sys.exit("Error: You must provide either an output file (-o) or use standard output (-s/--stdout).")

    input_path = None
    input_bytes = None
    input_text = None

    if args.input:
        if args.input == '-':
            if args.command == "encode":
                input_bytes = sys.stdin.buffer.read()
            else:
                input_text = sys.stdin.read()
        else:
            input_path = resolve(args.input)
            if not input_path.exists():
                sys.exit(f"Error: input file '{input_path}' not found.")
    else:
        if not sys.stdin.isatty():
            if args.command == "encode":
                input_bytes = sys.stdin.buffer.read()
            else:
                input_text = sys.stdin.read()
        else:
            sys.exit("Error: You must provide an input file (-i) or pipe data into the command.")
    
    if args.output:
        output_path = resolve(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        output_path = None

    if args.command == "encode":
        encode(input_path, output_path, getattr(args, "password", None), getattr(args, "stdout", False), getattr(args, "force", False), input_bytes=input_bytes)
    else:
        decode(input_path, output_path, getattr(args, "password", None), getattr(args, "stdout", False), input_text=input_text)


if __name__ == "__main__":
    main()
