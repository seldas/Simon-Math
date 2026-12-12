#!/bin/bash
cd "$(dirname "$0")" || exit 1

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is not installed. Please install Node.js >= 18 from https://nodejs.org or via: brew install node"
  read -p "Press Enter to exit..."
  exit 1
fi

echo "Starting Simon-Math CWP Workbook..."
(sleep 1.5 && open "http://localhost:3000") &
node server.js
