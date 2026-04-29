# Etapa de construcción (Build)
FROM node:20-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Etapa de producción (Nginx)
FROM nginx:alpine
# Copiar configuración de Nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf
# Copiar archivos estáticos de React construidos
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
