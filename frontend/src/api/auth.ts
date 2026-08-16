const API_BASE_URL = "/api";

// ============================================================
// TYPES
// ============================================================

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  login_ticket: string;
  email: string;
  message: string;
}

export interface RegisterRequest {
  full_name: string;
  email: string;
  phone_number: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserProfile {
  id: string;
  full_name: string;
  email: string;
  phone_number: string;
  is_verified: boolean;
}

// ============================================================
// GENERIC REQUEST HELPER
// ============================================================

async function authRequest<T = unknown>(
  path: string,
  body: unknown,
  token?: string,
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token
        ? { Authorization: `Bearer ${token}` }
        : {}),
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail?.[0]?.msg ||
        error?.detail ||
        "Request failed",
    );
  }

  return response.json();
}

// ============================================================
// REGISTER
// ============================================================

export async function register(
  credentials: RegisterRequest,
): Promise<void> {
  await authRequest(
    "/auth/register",
    credentials,
  );
}

// ============================================================
// EMAIL VERIFICATION
// ============================================================

export async function verifyEmail(
  email: string,
  code: string,
): Promise<void> {
  await authRequest(
    "/auth/verify-email",
    {
      email,
      code,
    },
  );
}

export async function resendEmailVerification(
  email: string,
  password: string,
): Promise<void> {
  await authRequest(
    "/auth/resend-email-verification",
    {
      email,
      password,
    },
  );
}

// ============================================================
// LOGIN
// ============================================================

export async function login(
  credentials: LoginRequest,
): Promise<LoginResponse> {
  return authRequest<LoginResponse>(
    "/auth/login",
    credentials,
  );
}

// ============================================================
// LOGIN OTP — EMAIL
// ============================================================

export async function sendLoginOtp(
  loginTicket: string,
): Promise<void> {
  await authRequest(
    "/auth/login/send-otp",
    {
      login_ticket: loginTicket,
    },
  );
}

export async function verifyLoginOtp(
  loginTicket: string,
  code: string,
): Promise<TokenResponse> {
  const tokens =
    await authRequest<TokenResponse>(
      "/auth/login/verify-otp",
      {
        login_ticket: loginTicket,
        code,
      },
    );

  localStorage.setItem(
    "access_token",
    tokens.access_token,
  );

  return tokens;
}

// ============================================================
// GOOGLE LOGIN
// ============================================================

export function startGoogleLogin(): void {
  window.location.assign(
    "/api/auth/google/login",
  );
}

export async function sendGoogleOtp(
  googleTicket: string,
): Promise<void> {
  await authRequest(
    "/auth/google/send-otp",
    {
      google_ticket: googleTicket,
    },
  );
}

export async function verifyGoogleOtp(
  googleTicket: string,
  code: string,
): Promise<TokenResponse> {
  const tokens =
    await authRequest<TokenResponse>(
      "/auth/google/verify-otp",
      {
        google_ticket: googleTicket,
        code,
      },
    );

  localStorage.setItem(
    "access_token",
    tokens.access_token,
  );

  return tokens;
}

// ============================================================
// PASSWORD CHANGE — EMAIL OTP
// ============================================================

export async function sendPasswordChangeOtp(): Promise<void> {
  const token = getAccessToken();

  await authRequest(
    "/auth/change-password/send-otp",
    {},
    token ?? undefined,
  );
}

export async function changePassword(
  code: string,
  new_password: string,
): Promise<void> {
  const token = getAccessToken();

  await authRequest(
    "/auth/change-password",
    {
      code,
      new_password,
    },
    token ?? undefined,
  );
}

// ============================================================
// PROFILE
// ============================================================

export async function getProfile(): Promise<UserProfile> {
  const token = getAccessToken();

  if (!token) {
    throw new Error(
      "You are not authenticated.",
    );
  }

  const response = await fetch(
    `${API_BASE_URL}/auth/me`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    },
  );

  if (!response.ok) {
    throw new Error(
      "Unable to load your profile.",
    );
  }

  return response.json();
}

// ============================================================
// PHONE NUMBER
//
// Phone is PROFILE DATA.
// It is NOT used for authentication or OTP.
// These endpoints will be connected when the
// corresponding backend routes are enabled.
// ============================================================

export async function sendPhoneChangeOtp(): Promise<void> {
  const token = getAccessToken();

  await authRequest(
    "/auth/change-phone/send-otp",
    {},
    token ?? undefined,
  );
}

export async function changePhone(
  phone_number: string,
  code: string,
): Promise<void> {
  const token = getAccessToken();

  await authRequest(
    "/auth/change-phone",
    {
      phone_number,
      code,
    },
    token ?? undefined,
  );
}

// ============================================================
// TOKEN / SESSION HELPERS
// ============================================================

export function getAccessToken(): string | null {
  return localStorage.getItem(
    "access_token",
  );
}

export function logout(): void {
  localStorage.removeItem(
    "access_token",
  );
}