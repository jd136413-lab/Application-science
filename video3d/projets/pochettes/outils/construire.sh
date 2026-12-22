cd /home/claude/v/src/app; export PATH=/home/claude/fl/flutter/bin:$PATH
flutter build web --release --no-tree-shake-icons --no-web-resources-cdn --base-href /Application-science/jouer/ --dart-define=SITE=true --dart-define=SUPABASE_URL=https://demo.supabase.co --dart-define=SUPABASE_KEY=demo --dart-define=VERSION=1.0.site 2>&1 | grep -vE "^$|wasm" | tail -8
