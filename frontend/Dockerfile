# Se construye desde la raíz del repositorio. docker build -f frontend/Dockerfile .
FROM node:24-alpine AS compilar
RUN npm install -g pnpm@12
WORKDIR /app
COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY frontend/ ./
RUN pnpm build

# La imagen final solo lleva los archivos ya compilados y un nginx sin privilegios.
FROM nginxinc/nginx-unprivileged:stable-alpine
LABEL org.opencontainers.image.authors="José Manuel Cañadas Berga"
COPY frontend/nginx.conf /etc/nginx/templates/default.conf.template
COPY --from=compilar /app/dist /usr/share/nginx/html
ENV API=http://api:8000
EXPOSE 8080
