import { useEffect, useState } from "react";

import {
  changePassword,
  changePhone,
  getProfile,
  sendPasswordChangeOtp,
  sendPhoneChangeOtp,
  type UserProfile,
} from "../../api/auth";

type Action =
  | "password"
  | "phone";

type Stage =
  | "method"
  | "phone"
  | "code";

export function SecuritySettings({
  onLogout,
}: {
  onLogout: () => void;
}) {
  const [profile, setProfile] =
    useState<UserProfile | null>(null);

  const [action, setAction] =
    useState<Action | null>(null);

  const [stage, setStage] =
    useState<Stage>("method");

  const [phone, setPhone] =
    useState("");

  const [newPassword, setNewPassword] =
    useState("");

  const [code, setCode] =
    useState("");

  const [error, setError] =
    useState("");

  const [status, setStatus] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  useEffect(() => {
    void (async () => {
      try {
        const current =
          await getProfile();

        setProfile(current);
        setPhone(
          current.phone_number,
        );
      } catch (caught) {
        setError(
          caught instanceof Error
            ? caught.message
            : "Unable to load profile.",
        );
      }
    })();
  }, []);

  const open = (
    next: Action,
  ) => {
    setAction(next);
    setStage(
      next === "phone"
        ? "phone"
        : "method",
    );
    setCode("");
    setNewPassword("");
    setError("");
    setStatus("");

    if (next === "phone") {
      setPhone("");
    } else {
      setPhone(
        profile?.phone_number ?? "",
      );
    }
  };

  const close = () => {
    setAction(null);
    setStage("method");
    setCode("");
    setNewPassword("");
    setError("");
  };

  async function sendCode(
    event: React.FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!action) {
      return;
    }

    try {
      setLoading(true);
      setError("");

      if (action === "password") {
        // OTP is sent to the user's EMAIL.
        await sendPasswordChangeOtp();
      } else {
        // OTP is also sent to the user's EMAIL.
        // The phone number is only the data
        // being changed.
        await sendPhoneChangeOtp();
      }

      setStage("code");
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Unable to send OTP.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function verifyCode(
    event: React.FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!action) {
      return;
    }

    try {
      setLoading(true);
      setError("");

      if (action === "password") {
        await changePassword(
          code,
          newPassword,
        );

        setStatus(
          "Password updated successfully.",
        );
      } else {
        await changePhone(
          phone,
          code,
        );

        setProfile(
          (current) =>
            current
              ? {
                  ...current,
                  phone_number:
                    phone,
                }
              : current,
        );

        setStatus(
          "Phone number updated successfully.",
        );
      }

      close();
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
    <section className="dashboard">
      <div className="settings-layout">

        {/* PROFILE */}
        <div className="dashboard-panel settings-panel">
          <p className="section-label">
            PROFILE
          </p>

          <h2>
            Account details
          </h2>

          <dl>
            <dt>Name</dt>
            <dd>
              {profile?.full_name ??
                "Loading…"}
            </dd>

            <dt>Email</dt>
            <dd>
              {profile?.email ?? "—"}
            </dd>

            <dt>Phone number</dt>
            <dd>
              {profile?.phone_number ||
                "Not provided"}
            </dd>
          </dl>
        </div>

        {/* SECURITY */}
        <div className="dashboard-panel settings-panel">
          <p className="section-label">
            SECURITY
          </p>

          <h2>
            Security controls
          </h2>

          <p>
            Sensitive account changes
            require verification through
            your registered email address.
          </p>

          <div className="settings-actions">
            <button
              className="primary-button"
              onClick={() =>
                open("password")
              }
            >
              Update password
            </button>

            <button
              className="secondary-button"
              onClick={() =>
                open("phone")
              }
            >
              Update phone number
            </button>
          </div>

          {status && (
            <p className="success-message">
              {status}
            </p>
          )}
        </div>

        <button
          className="secondary-button"
          onClick={onLogout}
        >
          Sign out
        </button>
      </div>

      {/* SECURITY MODAL */}
      {action && (
        <div className="otp-backdrop">
          <div
            className="otp-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="security-modal-title"
          >
            <button
              className="modal-close"
              type="button"
              onClick={close}
              aria-label="Close"
            >
              ×
            </button>

            {/* PASSWORD METHOD */}
            {action === "password" &&
              stage === "method" && (
                <div>
                  <p className="dashboard-eyebrow">
                    SECURITY CHECK
                  </p>

                  <h2 id="security-modal-title">
                    Verify your identity
                  </h2>

                  <p>
                    We'll send a one-time
                    verification code to
                    your registered email
                    address.
                  </p>

                  {error && (
                    <div className="login-error">
                      {error}
                    </div>
                  )}

                  <form
                    onSubmit={sendCode}
                  >
                    <button
                      className="primary-button"
                      disabled={loading}
                    >
                      {loading
                        ? "Sending…"
                        : "Send email OTP"}
                    </button>
                  </form>
                </div>
              )}

            {/* PHONE */}
            {action === "phone" &&
              stage === "phone" && (
                <form
                  onSubmit={sendCode}
                >
                  <p className="dashboard-eyebrow">
                    PHONE NUMBER
                  </p>

                  <h2 id="security-modal-title">
                    Update your phone
                  </h2>

                  <p>
                    Enter your new phone
                    number. We'll verify
                    the change using an OTP
                    sent to your email.
                  </p>

                  {error && (
                    <div className="login-error">
                      {error}
                    </div>
                  )}

                  <label>
                    New phone number

                    <input
                      type="tel"
                      value={phone}
                      onChange={(event) =>
                        setPhone(
                          event.target.value,
                        )
                      }
                      placeholder="+919876543210"
                      minLength={8}
                      maxLength={20}
                      required
                    />
                  </label>

                  <button
                    className="primary-button"
                    disabled={loading}
                  >
                    {loading
                      ? "Sending…"
                      : "Verify with email OTP"}
                  </button>
                </form>
              )}

            {/* OTP */}
            {stage === "code" && (
              <form
                onSubmit={verifyCode}
              >
                <p className="dashboard-eyebrow">
                  EMAIL VERIFICATION
                </p>

                <h2 id="security-modal-title">
                  Enter your OTP
                </h2>

                <p>
                  A verification code was
                  sent to your registered
                  email address.
                </p>

                {action === "phone" && (
                  <p>
                    New phone:{" "}
                    <strong>
                      {phone}
                    </strong>
                  </p>
                )}

                {error && (
                  <div className="login-error">
                    {error}
                  </div>
                )}

                {action ===
                  "password" && (
                  <label>
                    New password

                    <input
                      type="password"
                      minLength={8}
                      value={
                        newPassword
                      }
                      onChange={(event) =>
                        setNewPassword(
                          event.target.value,
                        )
                      }
                      placeholder="At least 8 characters"
                      required
                    />
                  </label>
                )}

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
                    minLength={4}
                    maxLength={10}
                    required
                  />
                </label>

                <button
                  className="primary-button"
                  disabled={loading}
                >
                  {loading
                    ? "Updating…"
                    : "Verify & update"}
                </button>

                <button
                  className="text-button"
                  type="button"
                  onClick={() => {
                    setStage(
                      action ===
                        "phone"
                        ? "phone"
                        : "method",
                    );
                    setCode("");
                    setError("");
                  }}
                >
                  Back
                </button>
              </form>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
