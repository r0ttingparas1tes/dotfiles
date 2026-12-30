# dotfiles

My dotfiles. It's currently migrating to fedora but most configs stay the same.

I use it on my desktop (i7-3930K, GTX 1060 6GB, 16 GB RAM) and my laptop (Acer Aspire A315-42).
It's a mess and it's built around my machines, so I don't recommend using it, it's here for archival purposes. 

## Install
In both cases it has to live in `~/Projects/dotfiles`.
To install in Arch, run `python3 setup/main.py`, in Fedora run `fedora/link_home.py`.

For now Fedora only links the files like stow does, down the line I'll slowly add the rest of functionality more sanely.
### Fedora

```sh
git clone https://codeberg.org/r0ttingparas1tes/dotfiles.git ~/Projects/dotfiles && \
python3 ~/Projects/dotfiles/fedora/installer.py
```

This only links the configs. It doesn't install packages, and it links everything in `home/`, nothing gets overriten, it gets backed up to .bk or .bk1, .bk2, etc.
### Arch
> **Heads up:** I used LLMs assistance to write the refactor of my setup script, i dont fully trust it and i will be replacing it and rewriting it on my own slowly.
```sh
git clone https://codeberg.org/r0ttingparas1tes/dotfiles.git ~/Projects/dotfiles \ 
python3 ~/Projects/dotfiles/setup/main.py
```

It asks which desktop you want and checks before adding Chaotic-AUR or installing packages. Use `--dry-run` to see what it would do first, or `--desktop niri|plasma|both` to skip the question.

## Structure

```
home/        my configuration files
resources/   wallpapers
fedora/      Fedora setup
setup/       Arch setup
```
