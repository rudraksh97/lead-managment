"use client";

import { useState, useEffect } from "react";
import { API_URL } from "@/lib/api";

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState("");
  const [idempotencyKey, setIdempotencyKey] = useState("");

  const [attorneysExist, setAttorneysExist] = useState<boolean | null>(null);

  useEffect(() => {
    // Check if any attorneys exist in the system
    fetch(`${API_URL}/auth/attorneys-exist`)
      .then(res => res.json())
      .then(data => setAttorneysExist(data))
      .catch(err => {
        console.error("Failed to check attorney existence", err);
        setAttorneysExist(true); // default to true on error to not block UI unnecessarily
      });

    // Generate UUID for idempotency key on component mount
    setIdempotencyKey(crypto.randomUUID());
  }, []);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    const formData = new FormData(e.currentTarget);
    formData.append("idempotency_key", idempotencyKey);

    try {
      const response = await fetch(`${API_URL}/leads`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Failed to submit lead");
      }

      setSuccess(true);
    } catch (err: any) {
      setError(err.message || "An unexpected error occurred");
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <main>
        <div className="container" style={{ textAlign: 'center' }}>
          <h1>Thank You!</h1>
          <p className="subtitle">Your application has been received successfully.</p>
          <div className="alert success">
            An attorney will review your information and reach out shortly. You should receive a confirmation email soon.
          </div>
          <button 
            className="btn" 
            onClick={() => {
              setSuccess(false);
              setIdempotencyKey(crypto.randomUUID());
            }}
          >
            Submit Another Lead
          </button>
        </div>
      </main>
    );
  }

  if (attorneysExist === false) {
    return (
      <main>
        <div className="container" style={{ textAlign: 'center' }}>
          <h1>Welcome to Alma!</h1>
          <p className="subtitle">System Setup Required</p>
          <div className="alert error" style={{ marginBottom: '2rem' }}>
            There are currently no attorneys registered in the system. Leads cannot be generated until at least one attorney account is created.
          </div>
          <a href="/register" className="btn" style={{ textDecoration: 'none', display: 'inline-block' }}>
            Create First Attorney Account
          </a>
        </div>
      </main>
    );
  }

  return (
    <main>
      <div className="container">
        <h1>Alma Lead Application</h1>
        <p className="subtitle">Please fill out the form below to get in touch with an attorney.</p>

        {error && <div className="alert error">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="first_name">First Name</label>
            <input type="text" id="first_name" name="first_name" required placeholder="Harvey" />
          </div>

          <div className="form-group">
            <label htmlFor="last_name">Last Name</label>
            <input type="text" id="last_name" name="last_name" required placeholder="Specter" />
          </div>

          <div className="form-group">
            <label htmlFor="email">Email Address</label>
            <input type="email" id="email" name="email" required placeholder="harvey@example.com" />
          </div>

          <div className="form-group">
            <label htmlFor="resume">Resume / CV (PDF)</label>
            <input type="file" id="resume" name="resume" accept=".pdf,.doc,.docx" required />
          </div>

          <button type="submit" className="btn" disabled={loading}>
            {loading ? "Submitting..." : "Submit Application"}
          </button>
        </form>
        
        <div style={{ marginTop: '2rem', textAlign: 'center' }}>
          <a href="/login" className="nav-link">Attorney Login</a>
        </div>
      </div>
    </main>
  );
}
