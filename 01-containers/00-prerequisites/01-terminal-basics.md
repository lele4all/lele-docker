# Terminal basics

Docker, Git, and almost every tool in LeLe are used from the terminal. This lesson covers the commands you will
type every day.

## Learning objectives

- Know where you are in the file system and move between folders.
- Create, read, copy, move, and delete files.
- Combine commands with pipes and read exit codes.

**Self-check:** if you can explain what `cat notes.txt | grep Docker` does and what an exit code of `0` means, skip to the
[next lesson](02-git-repositories-and-commits.md).

## Explanation

A terminal runs a **shell**, a program that reads the commands you type and runs them. LeLe uses Bash-compatible
shells: Bash on Linux and inside WSL2 on Windows, and zsh on macOS.

> **Windows:** open a WSL2 Ubuntu terminal, not PowerShell or Command Prompt. If you do not have WSL2 yet,
> follow the [Windows steps in lesson 7](07-install-docker.md#windows) first and come back.

Every shell session has a **current folder** (working directory). Relative paths such as `notes/docker.txt` start
from it; absolute paths such as `/home/ada` start from the root of the file system. `~` is a shortcut for your home folder.

| Command | What it does |
| --- | --- |
| `pwd` | Print the current folder |
| `ls`, `ls -l`, `ls -a` | List files; `-l` adds details, `-a` shows hidden files (names that start with `.`) |
| `cd <folder>`, `cd ..`, `cd ~` | Change folder; `..` is the parent folder |
| `mkdir -p <path>` | Create a folder, and any missing parents |
| `echo "text" > file` | Write text to a file, replacing its content |
| `echo "text" >> file` | Append text to a file |
| `cat <file>` | Print a file |
| `cp <from> <to>`, `mv <from> <to>` | Copy, and move or rename |
| `rm <file>` | Delete a file. There is no recycle bin |
| `<command> --help` | Show a command's options |

A **pipe** (`|`) sends one command's output into the next command's input. Small commands combined with pipes
are how you search logs and filter output, including `docker` output later.

Every command ends with an **exit code**: `0` means success, anything else means failure. `$?` holds the exit code
of the last command. Scripts and CI pipelines use exit codes to decide whether a step passed.

## Example

```bash
cd ~                                   # start from your home folder
mkdir -p lele-practice/notes           # create two nested folders
cd lele-practice
pwd                                    # prints /home/<you>/lele-practice

echo "Docker runs containers." > notes/docker.txt
echo "Images are templates." >> notes/docker.txt
cat notes/docker.txt
```

Output:

```text
Docker runs containers.
Images are templates.
```

Copy, rename, and delete:

```bash
cp notes/docker.txt notes/copy.txt
mv notes/copy.txt notes/backup.txt
ls notes                               # backup.txt  docker.txt
rm notes/backup.txt
```

Pipes and exit codes:

```bash
cat notes/docker.txt | grep Images     # prints: Images are templates.
wc -l notes/docker.txt                 # prints: 2 notes/docker.txt

ls missing-folder
echo $?                                # prints 2: ls failed
```

`ls missing-folder` prints `ls: cannot access 'missing-folder': No such file or directory`. On macOS the message
and the code (`1`) differ slightly; any non-zero code means failure.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--terminal-basics).

## Further reading

- [The Linux command line for beginners](https://ubuntu.com/tutorials/command-line-for-beginners), Ubuntu tutorial.
- `man <command>` shows the full manual of a command, for example `man ls`. Press `q` to quit.
