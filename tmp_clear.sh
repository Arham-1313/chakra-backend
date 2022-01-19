#!/bin/sh
matchdir="/media_files/preview"
find $matchdir -mtime +1 -type f -delete
