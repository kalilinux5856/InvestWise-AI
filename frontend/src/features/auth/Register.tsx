import { useState } from "react";

import {
  register,
  verifyEmail,
  type RegisterRequest,
} from "../../api/auth";

interface RegisterProps {
  onRegistered: () => void;
  onLogin: () => void;
}

export function Register({
  onRegistered,
  onLogin,
}: RegisterProps) {
  const [form, setForm] =
    useState<RegisterRequest>({
      full_name: "",
      email: "",
      phone_number: "",
      password: "",
    });

  const [stage, setStage] =
    useState<"details" | "verify">(
      "details",
    );

  const [code, setCode] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const update = (
    field: keyof RegisterRequest,
    value: string,
  ) => {
    setForm((current) => ({
      ...current,
      [field]: value,
    }));
  };

  async function submitDetails(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    try {
      setLoading(true);
      setError("");

      await register(form);

      setStage("verify");
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Registration failed.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function submitOtp(
    event: React.FormEvent,
  ) {
    event.preventDefault();

    try {
      setLoading(true);
      setError("");

      await verifyEmail(
        form.email,
        code,
      );

      onRegistered();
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

  return (
    <div className="auth-page">
      <div className="auth-card">
        {stage === "details" ? (
          <>
            <div className="auth-brand">
              INVESTWISE
            </div>

            <h1>
              Create your account
            </h1>

            <p>
              Create your InvestWise
              account. We'll send a
              verification code to your
              email address.
            </p>

            {error && (
              <div className="auth-error">
                {error}
              </div>
            )}

            <form
              onSubmit={submitDetails}
            >
              <label>
                Full name

                <input
                  value={form.full_name}
                  onChange={(event) =>
                    update(
                      "full_name",
                      event.target.value,
                    )
                  }
                  placeholder="Your full name"
                  required
                  minLength={2}
                  maxLength={100}
                />
              </label>

              <label>
                Email

                <input
                  type="email"
                  value={form.email}
                  onChange={(event) =>
                    update(
                      "email",
                      event.target.value,
                    )
                  }
                  placeholder="you@example.com"
                  required
                />
              </label>

              <label>
                Phone number

                <input
                  type="tel"
                  value={form.phone_number}
                  onChange={(event) =>
                    update(
                      "phone_number",
                      event.target.value,
                    )
                  }
                  placeholder="+919876543210"
                  required
                  minLength={8}
                  maxLength={20}
                />

                <small>
                  Used as your account contact
                  number. It is not used for OTP
                  authentication.
                </small>
              </label>

              <label>
                Password

                <input
                  type="password"
                  value={form.password}
                  onChange={(event) =>
                    update(
                      "password",
                      event.target.value,
                    )
                  }
                  placeholder="At least 8 characters"
                  required
                  minLength={8}
                />
              </label>

              <button
                type="submit"
                disabled={loading}
              >
                {loading
                  ? "Sending code…"
                  : "Continue"}
              </button>

              <button
                type="button"
                className="text-button"
                onClick={onLogin}
              >
                Already have an account?
                Sign in
              </button>
            </form>
          </>
        ) : (
          <>
            <div className="auth-brand">
              INVESTWISE
            </div>

            <h1>
              Verify your email
            </h1>

            <p>
              We sent a verification code
              to:
            </p>

            <strong>
              {form.email}
            </strong>

            {error && (
              <div className="auth-error">
                {error}
              </div>
            )}

            <form
              onSubmit={submitOtp}
            >
              <label>
                One-time code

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
                  minLength={4}
                  maxLength={10}
                />
              </label>

              <button
                type="submit"
                disabled={loading}
              >
                {loading
                  ? "Verifying…"
                  : "Verify and continue"}
              </button>

              <button
                type="button"
                className="text-button"
                onClick={() => {
                  setStage("details");
                  setCode("");
                  setError("");
                }}
              >
                Change details
              </button>
            </form>
          </>
        )}
      </div>
    </div>
  );
}