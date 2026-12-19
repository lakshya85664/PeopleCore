FROM node:22-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --no-audit --no-fund
COPY . .
RUN chown -R node:node /app
USER node
EXPOSE 4000
CMD ["npm","start"]
LABEL org.opencontainers.image.source=https://github.com/lakshya85664/PeopleCore
