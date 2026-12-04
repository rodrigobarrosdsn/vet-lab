# Development image: Compose mounts the source over /web and runs `next dev`.
# A production build (next build + next start) waits for a topic that deploys.
FROM node:22-alpine

WORKDIR /web
RUN chown node:node /web

# The image's `node` user has uid 1000, usually the host user's too, so files
# `next dev` writes through the bind mount (next-env.d.ts, AGENTS.md) are not root's.
USER node

COPY --chown=node:node package.json package-lock.json ./
RUN npm ci

COPY --chown=node:node . .

CMD ["npm", "run", "dev", "--", "--hostname", "0.0.0.0"]
