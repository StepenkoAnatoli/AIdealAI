---
title: The Linux command line
subject: 0612/system-administration
order: 1
levels: [3, 6]
sources: [wikibooks, python-docs, wikipedia-en]
further_reading: [mit-ocw]
---
# The Linux command line

Most of the world's web servers, cloud machines and supercomputers run Linux, and Android is built on the Linux kernel. Their administrators work mostly through a text **command line**, because it is precise, works over a slow remote connection, and can be automated. This lesson covers the shell and file system, permissions, processes, pipes and redirection, package managers, shell scripts, and secure remote login with SSH. The commands were run with GNU bash 5.2 on Linux; most work the same on macOS.

## The shell and the file system

A **terminal** is the window you type into; the **shell** is the program that reads your commands and runs them. The most common shell on Linux is **bash**; others include zsh (the default on recent macOS) and fish. A Linux system is the **Linux kernel**, first released by Linus Torvalds in 1991, plus tools, many from the GNU project, packaged together as a **distribution** such as Debian, Ubuntu or Fedora. Its design follows Unix, created at Bell Labs from around 1969.

The shell shows a **prompt**, often ending in `$` for an ordinary user and `#` for the administrator, **root**. A command is a program name followed by **options** (usually starting with `-`) and **arguments**:

```
ls -l /etc
```

runs the program `ls` (list files) with the option `-l` (long format) on the argument `/etc`.

Linux has a single tree of directories starting at the **root directory** `/`. There are no drive letters; extra disks are **mounted** at some point in the tree. Important places include `/home` (users' own files; yours is `~`), `/etc` (configuration), `/var/log` (log files), `/usr/bin` (installed programs) and `/tmp` (temporary files).

A **path** is **absolute** if it starts at `/`, like `/home/ada/notes.txt`, and **relative** if it starts from the current directory. `.` means the current directory and `..` its parent.

| Command | What it does |
|---|---|
| `pwd` | print the current (working) directory |
| `ls`, `ls -la` | list files; `-a` includes hidden files whose names start with `.` |
| `cd dir`, `cd ..`, `cd` | change directory; go up; go home |
| `mkdir dir` | make a directory |
| `cp a b`, `mv a b` | copy; move or rename |
| `rm file`, `rm -r dir` | remove a file; remove a directory and everything in it |
| `cat`, `less`, `head`, `tail` | show a file; page through it; first or last lines |
| `man ls`, `ls --help` | read the manual for a command |

Two warnings: `rm` has no recycle bin, and names are case-sensitive (`Notes.txt` and `notes.txt` are different files). Pressing **Tab** completes file and command names.

## Files, users and permissions

Linux is a multi-user system, so every file has an **owner**, a **group**, and a set of **permissions**. `ls -l` shows them as ten characters, for example `-rwxr-xr-x`:

- The first character is the type: `-` for a file, `d` for a directory, `l` for a symbolic link.
- Then three groups of three: permissions for the **user** (owner), the **group**, and **others** (everyone else).
- In each group, `r` means read, `w` write and `x` execute; `-` means that permission is absent.

For a directory, `r` lets you list its contents, `w` lets you create and delete files inside it, and `x` lets you enter it and reach files inside.

Permissions are often written as three **octal** digits, one per group, adding read = 4, write = 2, execute = 1. So `rwx` = 7, `r-x` = 5, `rw-` = 6 and `r--` = 4, and `rwxr-xr-x` is 755. The `chmod` command changes permissions, either with digits (`chmod 640 file`) or symbolically (`chmod u+x file` adds execute for the user; `chmod go-r file` removes read for group and others). `chown` changes the owner.

| Octal | Symbolic | Typical use |
|---|---|---|
| 755 | `rwxr-xr-x` | programs and scripts everyone may run |
| 644 | `rw-r--r--` | ordinary files others may read |
| 640 | `rw-r-----` | files a team group may read, others not |
| 600 | `rw-------` | private files, such as SSH private keys |

The **root** user can do anything, including destroying the system. Good practice, an example of the principle of least privilege, is to work as an ordinary user and use `sudo` ("superuser do") to run a single command with administrator rights when needed, for example `sudo apt update`. `sudo` asks for your password and records what was run, which helps later audits.

## Processes

A running program is a **process**. Each has a **process ID (PID)**, an owner, and a parent (the process that started it).

- `ps aux` lists all processes; `top` or `htop` shows them live, sorted by processor use.
- Ending a command with `&` runs it in the **background**, so the prompt returns at once; `jobs` lists background jobs and `fg` brings one back to the foreground. **Ctrl+C** interrupts the foreground program; **Ctrl+Z** pauses it.
- `kill PID` sends a **signal** to a process. The default, SIGTERM, politely asks it to finish (letting it save its work); `kill -9 PID` sends SIGKILL, which cannot be ignored, and should be a last resort because the program gets no chance to tidy up.

Long-running background services, such as a web server or the SSH server, are called **daemons**. On most current distributions they are managed by **systemd**: `systemctl status ssh` shows whether a service is running, `sudo systemctl restart ssh` restarts it, and `journalctl -u ssh` shows its log messages.

Every process also finishes with an **exit status**, a number where 0 means success and anything else means some kind of failure. The shell stores the last one in the variable `$?`. Exit statuses are how scripts decide what to do next.

## Pipes and redirection

The Unix idea is many small programs that each do one job well, connected together. Three standard streams make this possible: **standard input** (stdin), **standard output** (stdout) and **standard error** (stderr). By default input comes from the keyboard and both outputs go to the screen, but the shell can reconnect them:

| Syntax | Meaning |
|---|---|
| `cmd > file` | send output to a file, replacing it |
| `cmd >> file` | append output to a file |
| `cmd < file` | read input from a file |
| `cmd 2> file` | send error messages to a file |
| `cmd1 \| cmd2` | **pipe**: the output of cmd1 becomes the input of cmd2 |

Useful programs for pipelines include `grep` (keep matching lines), `sort`, `uniq` (collapse repeated adjacent lines; `-c` counts them), `wc -l` (count lines), `cut` (pick out fields) and `awk`, a small language for columns of text. Combined, they answer questions about large files in seconds, as Example 1 shows.

## Installing software with package managers

On Linux, software is normally installed from the distribution's **repositories** through a **package manager**, not by downloading installers from websites. A **package** contains a program plus information about the other packages it needs (its **dependencies**); the package manager fetches and installs those automatically, checks digital signatures to confirm the packages came from the distribution, and later updates everything together.

| Distribution family | Tool | Example |
|---|---|---|
| Debian, Ubuntu | `apt` | `sudo apt update` then `sudo apt install tree` |
| Fedora, Red Hat | `dnf` | `sudo dnf install tree` |
| Arch Linux | `pacman` | `sudo pacman -S tree` |

`apt update` refreshes the list of available versions and `apt upgrade` installs them, which is how security fixes arrive. Programming languages have their own package managers too, such as `pip` for Python and `npm` for JavaScript. Only install from sources you trust, and be very wary of instructions that pipe a script downloaded from the web straight into the shell, since that runs code you have not read with your own permissions.

## Shell scripts

A **shell script** is a text file of commands that the shell runs in order, turning a routine task into a single command. Scripts can use:

- **Variables**: `name="Ada"`, used as `"$name"`. There must be no spaces around `=`. Always put variables in double quotes when you use them, so that values containing spaces stay in one piece.
- **Arguments**: `$1`, `$2` and so on are the script's arguments, and `$#` is how many there are.
- **Command substitution**: `$(command)` is replaced by the command's output.
- **Conditions**: `if [ -r "$file" ]; then ... fi` tests something; `[ -d dir ]` tests for a directory, and `[ "$a" = "$b" ]` compares strings.
- **Loops**: `for f in *.txt; do ... done` repeats for each matching file.

The first line, the **shebang** `#!/usr/bin/env bash`, names the interpreter. Make the script executable with `chmod +x script.sh` and run it as `./script.sh` (the current directory is not searched for commands by default). `set -euo pipefail` makes bash stop at the first failing command, treat unset variables as errors, and notice failures inside pipelines. Good scripts print errors to stderr and exit with a non-zero status when they fail. For anything complicated, Python is usually clearer.

## Remote access with SSH

Servers are usually in a data centre or the cloud, so administrators log in over the network with **SSH (Secure Shell)**. SSH encrypts everything, including passwords and commands, and checks the server's identity. It replaced older tools such as Telnet that sent everything, passwords included, as readable text.

`ssh ada@server.example.org` opens a shell on the remote machine as user `ada`. The first time you connect, SSH shows the server's **host key fingerprint** and asks you to confirm it; it then remembers it in `~/.ssh/known_hosts`. If the key later changes unexpectedly, SSH warns loudly, because it could mean someone is intercepting the connection; find out why before continuing.

Better than passwords is **key-based login**:

1. On your own computer, `ssh-keygen -t ed25519` creates a key pair: a **private key** (keep it secret, permission 600, ideally protected with a passphrase) and a **public key** ending in `.pub`.
2. The public key is added to `~/.ssh/authorized_keys` on the server (the command `ssh-copy-id` does this).
3. When you log in, the server sends a challenge that only the holder of the private key can answer. The private key itself never leaves your computer.

Keys cannot be guessed like weak passwords, so many administrators then turn off password and direct root logins. `scp` and `rsync` copy files over SSH, for example `scp report.pdf ada@server.example.org:~/`.

## Worked examples

**Example 1: answering questions about a log with a pipeline.** A small web server log, `access.log`, has one request per line (client address, method, path, status):

```
203.0.113.5 GET /index.html 200
198.51.100.7 GET /about.html 200
203.0.113.5 GET /missing.png 404
192.0.2.44 POST /login 401
203.0.113.5 GET /index.html 200
198.51.100.7 GET /secret 403
192.0.2.44 POST /login 200
```

How many requests, and how many succeeded?

```
$ wc -l access.log
7 access.log
$ grep -c ' 200$' access.log
4
```

The pattern ` 200$` means a space, then 200, at the end of the line (`$`), so it does not match a 200 that appears elsewhere. Which clients made the most requests?

```
$ cut -d' ' -f1 access.log | sort | uniq -c | sort -rn
      3 203.0.113.5
      2 198.51.100.7
      2 192.0.2.44
```

Step by step: `cut -d' ' -f1` keeps field 1 (fields split by spaces), giving the seven addresses; `sort` puts identical addresses next to each other, which `uniq -c` needs, because it only merges *adjacent* duplicates; `uniq -c` counts each run; `sort -rn` sorts by that count, numerically (`-n`), largest first (`-r`). Which requests failed (status 400 or above)?

```
$ awk '$4 >= 400 {print $4, $3}' access.log
404 /missing.png
401 /login
403 /secret
```

`awk` splits each line into fields `$1` to `$4` and prints the status and path where the status is at least 400. Finally, `grep ' 404$' access.log > errors.txt` saves the matching line to a new file instead of the screen. (The addresses used are from ranges reserved for documentation, so they belong to no real machine.)

**Example 2: reading and setting permissions.** `stat -c '%A %a %n'` prints a file's permissions in both symbolic and octal form:

```
$ stat -c '%A %a %n' access.log
-rw-r--r-- 644 access.log
$ chmod 640 access.log
$ stat -c '%A %a %n' access.log
-rw-r----- 640 access.log
$ chmod u+x,go-r access.log
$ stat -c '%A %a %n' access.log
-rwx------ 700 access.log
```

Check: 640 is 6 = 4 + 2 (read and write) for the owner, 4 (read) for the group and 0 for others, so `rw-r-----`. Then `u+x` adds execute for the owner (6 + 1 = 7) and `go-r` removes read from group and others (4 − 4 = 0), giving 700. (A log file need not be executable; this only shows the notation.)

**Example 3: a small, careful script.** `count_status.sh` counts requests for several status codes and checks its input first:

```bash
#!/usr/bin/env bash
# Count lines per HTTP status code in a log file.
set -euo pipefail

if [ $# -ne 1 ]; then
    echo "usage: $0 LOGFILE" >&2
    exit 2
fi

log="$1"
if [ ! -r "$log" ]; then
    echo "cannot read $log" >&2
    exit 1
fi

for code in 200 401 403 404; do
    n=$(grep -c " $code\$" "$log" || true)
    echo "$code: $n"
done
```

Running it three ways, with the original log, a missing file and no argument:

```
$ chmod 755 count_status.sh
$ ./count_status.sh access.log; echo "exit code: $?"
200: 4
401: 1
403: 1
404: 1
exit code: 0
$ ./count_status.sh nosuch.log; echo "exit code: $?"
cannot read nosuch.log
exit code: 1
$ ./count_status.sh; echo "exit code: $?"
usage: ./count_status.sh LOGFILE
exit code: 2
```

Note the details: `>&2` sends error messages to stderr; the exit codes tell a calling program what happened; `"$log"` is quoted so file names with spaces work; and `|| true` is needed because `grep -c` exits with status 1 when it finds no matches, which `set -e` would otherwise treat as a fatal error.

## Common mistakes

- Running `rm -r` with a wrong or empty path; there is no undo. Check with `ls` first.
- Using `>` when you meant `>>`, overwriting a file instead of appending to it.
- Working as root all the time, or fixing a permission problem with `chmod 777`, which lets anyone change the file.
- Forgetting quotes around variables, so names with spaces split into several arguments.
- Putting spaces around `=` when setting a shell variable (`name = Ada` runs a command called `name`).
- Using `kill -9` first, so the program cannot save or clean up.
- Ignoring a "host key has changed" warning from SSH.
- Leaving a private key readable by others; SSH will refuse to use it.

## Key terms

- **Shell**: the program that reads typed commands and runs them, such as bash.
- **Absolute / relative path**: a location starting from `/` / one starting from the current directory.
- **Permissions**: read, write and execute rights for a file's owner, group and others.
- **Root / sudo**: the all-powerful administrator account / a command for running one command with administrator rights.
- **Process / PID**: a running program / its numeric identifier.
- **Signal**: a message to a process, such as SIGTERM (please stop) or SIGKILL (stop now).
- **Exit status**: the number a program returns when it ends; 0 means success.
- **Pipe**: connecting one command's output to another's input with `|`.
- **Package manager**: a tool that installs, updates and removes software and its dependencies.
- **Shebang**: the first line of a script, starting `#!`, naming its interpreter.
- **SSH key pair**: a private key kept secret and a public key placed on servers, used to log in without a password.

## Check yourself

1. What permissions does `chmod 750 run.sh` give, in symbolic form?
Answer: `rwxr-x---`: the owner can read, write and execute; the group can read and execute; others have no access.

2. Why must the input to `uniq -c` usually be sorted first?
Answer: `uniq` only merges duplicate lines that are next to each other, so identical lines spread through the file must first be brought together by `sort`.

3. What is the difference between `ls > list.txt` and `ls >> list.txt`?
Answer: `>` replaces the file's contents with the output; `>>` adds the output to the end of the file.

4. A program will not respond to `kill 4242`. What can you try, and why is it not the first choice?
Answer: `kill -9 4242` (SIGKILL), which cannot be ignored; it is a last resort because the program gets no chance to save data or clean up.

5. What does an exit status of 0 mean, and where does bash store the last one?
Answer: success; in the special variable `$?`.

6. When logging in with SSH keys, which key goes on the server, and which must never leave your computer?
Answer: the public key goes in the server's `~/.ssh/authorized_keys`; the private key stays on your computer.

7. Why is `sudo apt install tree` safer than downloading a program from a random website?
Answer: the package comes from the distribution's repository, its signature is checked, its dependencies are handled, and it will receive updates along with the rest of the system.

## Sources and further reading
- [Wikibooks](https://en.wikibooks.org): the book "Guide to Unix", for commands, files and permissions, and system administration.
- [MIT OpenCourseWare](https://ocw.mit.edu): computer science course materials on using the shell, operating systems and processes.
- [Python documentation](https://docs.python.org/3/): the `subprocess`, `shutil` and `pathlib` module pages, for when a shell script grows into a Python program.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Unix shell", "Bash (Unix shell)", "File-system permissions", "Pipeline (Unix)" and "Secure Shell".
