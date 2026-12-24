FROM nginx:1.27-alpine
COPY producto/web/nginx.conf /etc/nginx/conf.d/default.conf
COPY producto/web/index.html producto/web/styles.css producto/web/app.js producto/web/contrato-demo.yaml /usr/share/nginx/html/
COPY producto/web/vendor /usr/share/nginx/html/vendor
