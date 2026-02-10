#!/bin/bash

mkdir -p _DATA/zeek

sudo docker-compose down
sudo docker-compose up -d --build --force-recreate