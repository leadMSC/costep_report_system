#!/bin/sh
# MSC 리포트 Supabase 깨우기 (무료 요금제는 7일 동안 요청이 없으면 일시정지됨)
# VPS: /opt/msc-report-keepalive/keepalive.sh , 크론 하루 2번
# 공개 키(브라우저 페이지에 들어 있는 publishable key)만 쓴다: /opt/msc-report-keepalive/key
DIR=/opt/msc-report-keepalive
URL=https://yddencwikwzllnsoalbg.supabase.co
KEY=$(cat "$DIR/key")
# auth 상태(200 = 켜짐) + DB 를 거치는 조회 1건(anon 은 권한이 없어 401/42501 이 정상 — DB 까지 요청이 닿았다는 뜻)
AUTH=$(curl -s -m 30 -o /dev/null -w '%{http_code}' -H "apikey: $KEY" "$URL/auth/v1/health")
REST=$(curl -s -m 30 -o /dev/null -w '%{http_code}' -H "apikey: $KEY" "$URL/rest/v1/programs?select=id&limit=1")
echo "$(date '+%F %T') auth=$AUTH rest=$REST" >> "$DIR/keepalive.log"
tail -n 200 "$DIR/keepalive.log" > "$DIR/keepalive.log.tmp" && mv "$DIR/keepalive.log.tmp" "$DIR/keepalive.log"
