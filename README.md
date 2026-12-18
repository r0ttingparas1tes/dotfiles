# dotfiles 4 archlinux

Personal dotfiles for my Arch installation. It's for my multiple devices and it's a mess, so I don't recommend anyone use it.

Currently tuned for my i7-3930K desktop (GTX 1060 6GB, 16 GB RAM) and my Acer Aspire A315-42 laptop.

## Install

My repos live in ~/repos/, the dotfiles expect it to be on that directory, I will change it to the modern XDG standard eventually, for now just do:

```
git clone https://codeberg.org/r0ttingparas1tes/dotfiles.git ~/repos/dotfiles && python3 ~/repos/dotfiles/setup/main.py
```

## Layout

```
home/        mirrors $HOME (.config, .local/bin, shell dotfiles)
scripts/     scripts that get deployed somewhere, mostly misc stuff
resources/   colors and wallpapers
setup/       installer and package lists and fixed
```
