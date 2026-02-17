#!/bin/sh
# Windows and Linux can run this script to update the submodules 2> nul
# to the latest commit on the master branch.                     2> nul

git submodule update --remote --merge
