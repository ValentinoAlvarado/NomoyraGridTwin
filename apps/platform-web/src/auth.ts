import {
  InMemoryWebStorage,
  UserManager,
  WebStorageStateStore
} from "oidc-client-ts";

const authority = (import.meta.env.VITE_OIDC_AUTHORITY || "").trim();
const clientId = (import.meta.env.VITE_OIDC_CLIENT_ID || "").trim();
const redirectUri = (import.meta.env.VITE_OIDC_REDIRECT_URI || "").trim();
const postLogoutRedirectUri = (import.meta.env.VITE_OIDC_POST_LOGOUT_REDIRECT_URI || redirectUri).trim();
const scope = (import.meta.env.VITE_OIDC_SCOPE || "openid profile").trim();

export const oidcConfigured = Boolean(authority && clientId && redirectUri);

const manager = oidcConfigured
  ? new UserManager({
      authority,
      client_id: clientId,
      redirect_uri: redirectUri,
      post_logout_redirect_uri: postLogoutRedirectUri || undefined,
      response_type: "code",
      scope,
      automaticSilentRenew: false,
      monitorSession: false,
      loadUserInfo: false,
      // The OIDC user/access token is volatile and disappears on full page reload.
      userStore: new WebStorageStateStore({ store: new InMemoryWebStorage() }),
      // Only the short-lived PKCE interaction state/code verifier survives the redirect.
      stateStore: new WebStorageStateStore({ store: window.sessionStorage })
    })
  : null;

export async function beginOidcLogin(): Promise<void> {
  if (!manager) {
    throw new Error("OIDC is not configured. Set authority, client ID and redirect URI.");
  }
  await manager.signinRedirect();
}

export async function completeOidcCallback(): Promise<string | null> {
  if (!manager) return null;
  const query = new URLSearchParams(window.location.search);
  if (!query.has("code") && !query.has("error")) return null;

  const user = await manager.signinRedirectCallback();
  window.history.replaceState({}, document.title, window.location.pathname + window.location.hash);
  if (!user.access_token || user.expired) {
    throw new Error("El proveedor de identidad no devolvió un access token vigente.");
  }
  return user.access_token;
}

export async function signOutOidc(): Promise<void> {
  if (!manager) return;
  const currentUser = await manager.getUser();
  if (currentUser) {
    await manager.signoutRedirect();
  } else {
    await manager.removeUser();
  }
}
