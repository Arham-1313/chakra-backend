#!/bin/sh
matchdir="./media/tmp"
find $matchdir -mtime +1 -type f -delete
