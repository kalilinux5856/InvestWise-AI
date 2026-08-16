import { useState } from "react";

import {
  login,
  resendEmailVerification,
  sendGoogleOtp,
  sendLoginOtp,
  startGoogleLogin,
  verifyEmail,
  verifyGoogleOtp,
  verifyLoginOtp,
  type LoginResponse,
} from "../../api/auth";

interface LoginProps {
  onLogin?: () => void;
  onRegister?: () => void;
}

function callbackParam(name: string): string {
  return (
    new URLSearchParams(
      window.location.search,
    ).get(name) ?? ""
  );
}

export function Login({
  onLogin,
  onRegister,
}: LoginProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] =
    useState("");

  const [challenge, setChallenge] =
    useState<LoginResponse | null>(null);

  const [code, setCode] = useState("");

  const [stage, setStage] =
    useState<"credentials" | "code">(
      "credentials",
    );

  const [unverified, setUnverified] =
    useState(false);

  const [verificationCode, setVerificationCode] =
    useState("");

  const [verificationStage, setVerificationStage] =
    useState<"code" | "resend">("code");

  const [googleTicket, setGoogleTicket] =
    useState(() =>
      callbackParam("google_ticket"),
    );

  const [googleCode, setGoogleCode] =
    useState("");

  const [googleStage, setGoogleStage] =
    useState<"code" | "resend">("resend");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState(() =>
      callbackParam("auth_error"),
    );

  // ==========================================================
  // NORMAL LOGIN
  // ==========================================================

  async function submitCredentials(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    try {
      setLoading(true);
      setError("");

      const result = await login({
        email,
        password,
      });

      setChallenge(result);
      setStage("credentials");
    } catch (caught) {
      const message =
        caught instanceof Error
          ? caught.message
          : "Login failed.";

      if (
        message ===
        "Verify your email before logging in"
      ) {
        setUnverified(true);
        setVerificationStage("resend");
        setError("");
      } else {
        setError(message);
      }
    } finally {
      setLoading(false);
    }
  }

  // ==========================================================
  // LOGIN OTP
  // ==========================================================

  async function sendCode(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    if (!challenge) return;

    try {
      setLoading(true);
      setError("");

      await sendLoginOtp(
        challenge.login_ticket,
      );

      setStage("code");
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Unable to send a code.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function verifyCode(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    if (!challenge) return;

    try {
      setLoading(true);
      setError("");

      await verifyLoginOtp(
        challenge.login_ticket,
        code,
      );

      onLogin?.();
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Verification failed.",
      );
    } finally {
      setLoading(false);
    }
  }

  // ==========================================================
  // EMAIL VERIFICATION
  // ==========================================================

  async function resendVerificationCode(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    try {
      setLoading(true);
      setError("");

      await resendEmailVerification(
        email,
        password,
      );

      setVerificationStage("code");
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Unable to send a code.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function finishEmailVerification(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    try {
      setLoading(true);
      setError("");

      await verifyEmail(
        email,
        verificationCode,
      );

      const result = await login({
        email,
        password,
      });

      setUnverified(false);
      setChallenge(result);
      setStage("credentials");
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Verification failed.",
      );
    } finally {
      setLoading(false);
    }
  }

  // ==========================================================
  // GOOGLE LOGIN
  // ==========================================================

  async function sendGoogleCode(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    if (!googleTicket) return;

    try {
      setLoading(true);
      setError("");

      await sendGoogleOtp(
        googleTicket,
      );

      setGoogleStage("code");
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Unable to send a code.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function verifyGoogleCode(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    if (!googleTicket) return;

    try {
      setLoading(true);
      setError("");

      await verifyGoogleOtp(
        googleTicket,
        googleCode,
      );

      onLogin?.();
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Verification failed.",
      );
    } finally {
      setLoading(false);
    }
  }

  // ==========================================================
  // UI
  // ==========================================================

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-brand">
          INVESTWISE
        </div>

        <h1>Welcome back</h1>

        <p>
          Sign in to access your investment
          dashboard.
        </p>

        {error && (
          <div className="auth-error">
            {error}
          </div>
        )}

        {/* ================================================= */}
        {/* NORMAL LOGIN                                      */}
        {/* ================================================= */}

        {!challenge &&
          !googleTicket &&
          !unverified && (
            <form
              onSubmit={
                submitCredentials
              }
            >
              <label>
                Email

                <input
                  type="email"
                  value={email}
                  onChange={(event) =>
                    setEmail(
                      event.target.value,
                    )
                  }
                  placeholder="you@example.com"
                  required
                />
              </label>

              <label>
                Password

                <input
                  type="password"
                  value={password}
                  onChange={(event) =>
                    setPassword(
                      event.target.value,
                    )
                  }
                  placeholder="Password"
                  required
                />
              </label>

              <button
                type="submit"
                disabled={loading}
              >
                {loading
                  ? "Checking account…"
                  : "Sign in"}
              </button>

              <div className="auth-divider">
                or
              </div>

              <button
                className="google-icon-button"
                type="button"
                aria-label="Continue with Google"
                title="Continue with Google"
                onClick={
                  startGoogleLogin
                }
              >
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path fill="#4285F4" d="M21.35 12.23c0-.71-.06-1.22-.2-1.76H12v3.45h5.37c-.11.86-.72 2.15-2.08 3.02l-.02.12 3.02 2.34.21.02c1.93-1.78 2.85-4.4 2.85-7.19Z" />
                  <path fill="#34A853" d="M12 21.75c2.63 0 4.84-.87 6.45-2.36l-3.07-2.38c-.82.57-1.92.97-3.38.97a5.85 5.85 0 0 1-5.52-4.04l-.11.01-3.14 2.43-.04.1A9.75 9.75 0 0 0 12 21.75Z" />
                  <path fill="#FBBC05" d="M6.48 13.94A5.9 5.9 0 0 1 6.17 12c0-.67.12-1.31.3-1.94v-.13L3.3 7.47l-.1.05A9.75 9.75 0 0 0 2.25 12c0 1.62.39 3.15.95 4.47l3.28-2.53Z" />
                  <path fill="#EA4335" d="M12 6.02c1.84 0 3.08.8 3.79 1.46l2.77-2.7C16.83 3.16 14.63 2.25 12 2.25a9.75 9.75 0 0 0-8.8 5.27l3.27 2.54A5.87 5.87 0 0 1 12 6.02Z" />
                </svg>
              </button>

              <button
                type="button"
                className="text-button"
                onClick={onRegister}
              >
                New to InvestWise?
                Create an account
              </button>
            </form>
          )}

        {/* ================================================= */}
        {/* NORMAL LOGIN EMAIL OTP                            */}
        {/* ================================================= */}

        {challenge && (
          <div className="auth-modal">
            <button
              className="modal-close"
              type="button"
              aria-label="Close"
              onClick={() => {
                setChallenge(null);
                setCode("");
                setError("");
              }}
            >
              ×
            </button>

            {stage === "credentials" ? (
              <form
                onSubmit={sendCode}
              >
                <h2>
                  TWO-FACTOR
                  AUTHENTICATION
                </h2>

                <p>
                  We'll send a secure
                  verification code to:
                </p>

                <strong>
                  {challenge.email}
                </strong>

                {error && (
                  <div className="auth-error">
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                >
                  {loading
                    ? "Sending…"
                    : "Send OTP"}
                </button>
              </form>
            ) : (
              <form
                onSubmit={verifyCode}
              >
                <h2>
                  TWO-FACTOR
                  AUTHENTICATION
                </h2>

                <p>
                  Enter the verification
                  code sent to:
                </p>

                <strong>
                  {challenge.email}
                </strong>

                {error && (
                  <div className="auth-error">
                    {error}
                  </div>
                )}

                <input
                  inputMode="numeric"
                  autoComplete="one-time-code"
                  value={code}
                  onChange={(event) =>
                    setCode(
                      event.target.value,
                    )
                  }
                  placeholder="123456"
                  required
                />

                <button
                  type="submit"
                  disabled={loading}
                >
                  {loading
                    ? "Verifying…"
                    : "Verify & sign in"}
                </button>

                <button
                  className="text-button"
                  type="button"
                  onClick={() =>
                    setStage(
                      "credentials",
                    )
                  }
                >
                  Send another code
                </button>
              </form>
            )}
          </div>
        )}

        {/* ================================================= */}
        {/* EMAIL VERIFICATION                                */}
        {/* ================================================= */}

        {unverified && (
          <div className="auth-modal">
            <button
              className="modal-close"
              type="button"
              aria-label="Close"
              onClick={() => {
                setUnverified(false);
                setError("");
              }}
            >
              ×
            </button>

            {verificationStage ===
            "resend" ? (
              <form
                onSubmit={
                  resendVerificationCode
                }
              >
                <h2>
                  EMAIL VERIFICATION
                </h2>

                <p>
                  This account needs email
                  verification before you
                  can sign in.
                </p>

                <strong>
                  {email}
                </strong>

                {error && (
                  <div className="auth-error">
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                >
                  {loading
                    ? "Sending…"
                    : "Send verification code"}
                </button>
              </form>
            ) : (
              <form
                onSubmit={
                  finishEmailVerification
                }
              >
                <h2>
                  EMAIL VERIFICATION
                </h2>

                <p>
                  Enter the code sent to:
                </p>

                <strong>
                  {email}
                </strong>

                {error && (
                  <div className="auth-error">
                    {error}
                  </div>
                )}

                <input
                  inputMode="numeric"
                  autoComplete="one-time-code"
                  value={
                    verificationCode
                  }
                  onChange={(event) =>
                    setVerificationCode(
                      event.target.value,
                    )
                  }
                  placeholder="123456"
                  required
                />

                <button
                  type="submit"
                  disabled={loading}
                >
                  {loading
                    ? "Verifying…"
                    : "Verify & continue"}
                </button>

                <button
                  className="text-button"
                  type="button"
                  onClick={() => {
                    setVerificationStage(
                      "resend",
                    );
                    setError("");
                  }}
                >
                  Send another code
                </button>
              </form>
            )}
          </div>
        )}

        {/* ================================================= */}
        {/* GOOGLE EMAIL OTP                                  */}
        {/* ================================================= */}

        {googleTicket && (
          <div className="auth-modal">
            <button
              className="modal-close"
              type="button"
              aria-label="Close"
              onClick={() => {
                setGoogleTicket("");
                setGoogleCode("");
                setError("");
              }}
            >
              ×
            </button>

            {googleStage === "resend" ? (
              <form
                onSubmit={
                  sendGoogleCode
                }
              >
                <h2>
                  GOOGLE SIGN-IN
                </h2>

                <p>
                  We'll send a verification
                  code to the email associated
                  with your Google account.
                </p>

                {error && (
                  <div className="auth-error">
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                >
                  {loading
                    ? "Sending…"
                    : "Send verification code"}
                </button>
              </form>
            ) : (
              <form
                onSubmit={
                  verifyGoogleCode
                }
              >
                <h2>
                  GOOGLE SIGN-IN
                </h2>

                <p>
                  Enter the verification
                  code sent to your email.
                </p>

                {error && (
                  <div className="auth-error">
                    {error}
                  </div>
                )}

                <input
                  inputMode="numeric"
                  autoComplete="one-time-code"
                  value={googleCode}
                  onChange={(event) =>
                    setGoogleCode(
                      event.target.value,
                    )
                  }
                  placeholder="123456"
                  required
                />

                <button
                  type="submit"
                  disabled={loading}
                >
                  {loading
                    ? "Verifying…"
                    : "Verify & sign in"}
                </button>

                <button
                  className="text-button"
                  type="button"
                  onClick={() => {
                    setGoogleStage(
                      "resend",
                    );
                    setError("");
                  }}
                >
                  Send another code
                </button>
              </form>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
