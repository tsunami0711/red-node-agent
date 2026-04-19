#!/bin/bash
cd /Users/macbook/gitRepos/red-node-agent
PYTHONPATH=. uvicorn backend.main:app --reload
