#!/bin/bash
cd "/c/Users/Ali Huzaifa/Desktop/youtube-channel/RestoraScience/Video_03_History_of_the_Universe" || exit
echo "time $(date +%H:%M) | scripts $(ls Script/chapter_*.md 2>/dev/null | wc -l)/24 | narration done $(ls Voiceover/chapter_*/timing.json 2>/dev/null | wc -l)/24 | picture search $(grep -c ' new candidates' Editing/search_log.txt 2>/dev/null)/24 chapters | images downloaded $(ls Assets/Images 2>/dev/null | wc -l) | chapters built $(ls Editing/chapter_projects/chapter_*.mp4 2>/dev/null | wc -l)/24 | final film $(ls Final/*.mp4 2>/dev/null | wc -l)"
