import { setupServer } from 'msw/node';
import { handlers } from './handlers';

/**
 * MSW Node server for Vitest (jsdom) environment.
 * Intercepted by Node-level fetch — works without a browser.
 */
export const server = setupServer(...handlers);
