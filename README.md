# b64tool

A simple single file command-line tool to encode any file into Base64 text and decode it back to its original format. Nothing complex but still useful.

This tool is especially useful for sending documents or binary files through systems that only allow text input or restrict file attachments. By converting your files into plain Base64 text, you can bypass those limitations and easily reconstruct the original file at the destination.

## Features

- **Encode/Decode**: Quickly convert any file into a Base64 encoded text file, and decode it back precisely.
- **Password Encryption**: Supports optional password encryption for security. When a password is provided, the tool bypasses standard Base64 encoding entirely and encrypts the raw file directly using Fernet, generating a highly secure and optimized plain-text token.
- **Piping & Standard Output**: Output text or raw binary data directly to your terminal. Includes safety limits to prevent terminal overflow when encoding, with optional bypasses for shell pipes (useful for packing entire small files into URLs or even QR codes!).
- *Encryption details*: It utilizes symmetric encryption via the **Fernet** algorithm (which uses AES in CBC mode with a 128-bit key for encryption and HMAC using SHA256 for authentication). The 32-byte encryption key is derived from the user-provided password using a `SHA-256` hash.

## Prerequisites

To use the password encryption feature, you need to install the `cryptography` Python library.

```bash
pip install cryptography
```

## Make it a Global Command (Optional)

Instead of typing `python b64tool.py` every time and needing to be in the same directory, you can configure your system to run the tool globally as a simple command (e.g., `b64tool -h`) from any directory.

### For Linux and macOS

Since both operating systems share a Unix-like environment, the process is identical. We will make the script executable and create a symbolic link in a directory that is available in your `$PATH`.

1. **Make the script executable:**
   Open a terminal and navigate to the directory where the script is located, then run:
   ```bash
   chmod +x b64tool.py
   ```

2. **Create a symbolic link:**
   Create a link to the script in a standard local binaries folder, like `~/.local/bin`:
   ```bash
   # Ensure the directory exists
   mkdir -p ~/.local/bin
   
   # Create the symbolic link (use the absolute path to your file)
   ln -s /absolute/path/to/b64tool/b64tool.py ~/.local/bin/b64tool
   ```
   *(Note: Make sure `~/.local/bin` is in your `$PATH`. If it isn't, add `export PATH="$HOME/.local/bin:$PATH"` to your `~/.bashrc` or `~/.zshrc`).*

3. **Ready!** You can now open a new terminal and simply type `b64tool` from anywhere.

### For Windows

In Windows, the most reliable way to make the script globally available from any directory (Command Prompt or PowerShell) is by creating a simple executable wrapper (`.bat` or `.cmd` file) inside a directory that belongs to your system's `PATH`.

1. **Create a custom folder for your scripts** (if you don't have one). For example: `C:\Scripts`.
2. **Add that folder to your System PATH:**
   - Press the Windows Key and search for "Environment Variables" (or "Edit the system environment variables").
   - Click the "Environment Variables..." button.
   - Under "User variables", find the `Path` variable and edit it.
   - Click "New" and add your path: `C:\Scripts`, then save and apply.
3. **Create the wrapper file:**
   - Inside your `C:\Scripts` folder, create a new text file and name it `b64tool.bat` (make sure it doesn't end in `.txt`).
   - Open `b64tool.bat` with Notepad and paste the following line:
     ```bat
     @echo off
     python "C:\absolute\path\to\b64tool.py" %*
     ```
     *(Make sure to replace the path with the exact location of your python script)*.
4. **Ready!** Open a new Command Prompt or PowerShell, and you can now type `b64tool` from anywhere.

## Usage

### Encode a file

To encode a file to Base64 (with an optional password):

```bash
python b64tool.py encode -i <input_file> [-o <output_txt_file> | -s] [-p <password>]
```

**Example:**
```bash
python b64tool.py encode -i photo.jpg -o encoded.txt
```
**With password:**
```bash
python b64tool.py encode -i photo.jpg -o encoded.txt -p mysecret
```

### Decode a file

To decode a Base64 text file back to its original format (providing the password if one was used):

```bash
python b64tool.py decode -i <input_txt_file> [-o <output_file> | -s] [-p <password>]
```

**Example:**
```bash
python b64tool.py decode -i encoded.txt -o photo_restored.jpg
```
**With password:**
```bash
python b64tool.py decode -i encoded.txt -o photo_restored.jpg -p mysecret
```

### Stream Pipes (Standard Input / Output)

Instead of forcing you to save the output to a file using `-o` or read from a file using `-i`, you can use the `-s` (`--stdout`) flag to print the data directly or simply omit `-i` to read piped data from other programs.

**Reading from Pipes (Standard Input)**:
If you omit the `-i` parameter (or pass `-i -`), the tool natively accepts binary or text streams through a standard pipe `|`. This is incredibly useful for decoding tokens coming from HTTP requests, logs, or echoing strings on the fly!

**Encoding to terminal (Standard Output)**:
When you encode using `-s`, the resulting text is printed straight to your terminal. As a safety measure, if the generated text exceeds 4,000 characters, the tool will block the output to prevent overflowing your terminal buffer. 
* *Use case limit bypass:* If you specifically want to bypass this limit to pipe the result into another program (e.g., `>` or `|`), you can append the `--force` flag.
* *Bonus:* For very small files, dumping them into your terminal this way allows you to seamlessly copy and embed complete files inside URLs or QR codes without any problems!

**Decoding to terminal (Standard Output)**:
When decoding using `-s`, the tool will output the raw, original binary data without limits. This is perfect for feeding binary data streams directly back into other shell tools.

**The 4 I/O Combinations (Unix Philosophy):**

This tool acts as a perfect data stream mirror. You can freely mix and match file reading/writing with shell pipes, achieving 100% interoperability with other Unix utilities:

1. **File ➔ File** (Standard)
   Read from disk, write to disk.
   ```bash
   b64tool encode -i photo.jpg -o token.txt
   ```

2. **Pipe ➔ File** (Standard Input to disk)
   Download a binary file from the internet through a pipe, immediately encrypt it on the fly, and dump the secure token to your hard drive (no intermediate files created).
   ```bash
   curl -s "http://example.com/logo.png" | b64tool encode -p secret_pass -o secure_token.txt
   ```

3. **File ➔ Pipe** (Disk to Standard Output)
   Read a token from disk and dump the raw decoded binary stream directly into a media player.
   ```bash
   b64tool decode -i video_token.txt -s | mpv -
   ```
   *(Note: If you use this approach to `encode -s` texts exceeding 4,000 characters, append the `--force` flag!)*

4. **Pipe ➔ Pipe** (The Full Pipeline)
   Data flies in from one program, gets decoded on the fly, and gets piped straight into another program. The data never touches your hard drive.
   ```bash
   # Read encoded archive -> decode in memory -> unzip in memory
   cat my_archive_token.txt | b64tool decode -s | tar -xz
   
   # Echo a string -> decode it -> search for a word
   echo "YmFzZTY0Cg==" | b64tool decode -s | grep "base"
   ```

## Useful Tips & Technical Details

- **Sending multiple files:** Base64 translates a *single* file into a text string. If you need to bypass file blockages to send multiple files or entire directories, we highly recommend compressing them into a single archive (like `.zip` or `.tar.gz`) first. Then, encode that single compressed file with `b64tool`.
- **Base64 size overhead:** In the Base64 system, every 6 bits of actual binary data is mapped to an 8-bit ASCII character. Consequently, every 3 original bytes get encoded into 4 text characters. This natively increases the final text file size by roughly **33%** compared to the original file.
- **Encryption size efficiency:** Using a password (`-p`) encrypts your file directly using the Fernet algorithm, rather than wrapping an already-Base64-encoded string (avoiding "double-encoding"). While Fernet intrinsically adds essential cryptographic structures (like an IV, timestamp, and HMAC signature) before giving out the final URL-safe Base64 token, skipping the redundant Base64 prep-step significantly minimizes the final file size overhead.
