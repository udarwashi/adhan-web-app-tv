# Static site: nginx serves index.html, fonts/ and audio/. Nothing is built.
FROM nginx:stable-alpine

COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/
COPY fonts/ /usr/share/nginx/html/fonts/
COPY audio/ /usr/share/nginx/html/audio/

EXPOSE 80
