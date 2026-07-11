"use client";

import { useState, useEffect } from "react";
import { API_URL, fetchWithAuth } from "@/lib/api";
import { useRouter } from "next/navigation";

export default function InternalDashboard() {
  const [leads, setLeads] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    fetchLeads();
  }, []);

  const fetchLeads = async () => {
    try {
      const res = await fetchWithAuth("/leads");
      if (res && res.ok) {
        const data = await res.json();
        setLeads(data);
      }
    } catch (err) {
      console.error("Failed to fetch leads", err);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    router.push("/login");
  };

  const markReachedOut = async (leadId: string) => {
    try {
      const res = await fetchWithAuth(`/leads/${leadId}/state?state=REACHED_OUT`, {
        method: "PATCH",
      });
      if (res && res.ok) {
        // Optimistic UI update
        setLeads(leads.map(lead => 
          lead.id === leadId ? { ...lead, state: "REACHED_OUT" } : lead
        ));
      }
    } catch (err) {
      console.error("Failed to update lead", err);
    }
  };

  const downloadResume = async (leadId: string, firstName: string, lastName: string) => {
    try {
      const res = await fetchWithAuth(`/leads/${leadId}/resume`);
      if (res && res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `Resume_${firstName}_${lastName}.pdf`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        a.remove();
      } else {
        alert("Resume file not found.");
      }
    } catch (err) {
      console.error("Failed to download resume", err);
    }
  };

  if (loading) {
    return <main><div className="container" style={{ textAlign: 'center' }}>Loading dashboard...</div></main>;
  }

  return (
    <main style={{ maxWidth: '1400px' }}>
      <div className="dashboard-header">
        <div>
          <h1>Attorney Dashboard</h1>
          <p style={{ color: '#6b7280', margin: 0 }}>Manage your assigned leads.</p>
        </div>
        <button onClick={handleLogout} className="btn btn-small" style={{ backgroundColor: '#4b5563' }}>
          Sign Out
        </button>
      </div>

      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Status</th>
              <th>Submitted At</th>
              <th>Resume</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {leads.length === 0 ? (
              <tr>
                <td colSpan={6} style={{ textAlign: 'center', color: '#6b7280' }}>
                  No leads assigned to you yet.
                </td>
              </tr>
            ) : (
              leads.map((lead) => (
                <tr key={lead.id}>
                  <td style={{ fontWeight: 500 }}>{lead.first_name} {lead.last_name}</td>
                  <td>{lead.email}</td>
                  <td>
                    <span className={`badge ${lead.state.toLowerCase()}`}>
                      {lead.state === 'REACHED_OUT' ? 'Reached Out' : 'Pending'}
                    </span>
                  </td>
                  <td>{new Date(lead.created_at).toLocaleDateString()}</td>
                  <td>
                    <button 
                      onClick={() => downloadResume(lead.id, lead.first_name, lead.last_name)}
                      className="nav-link"
                      style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
                    >
                      Download
                    </button>
                  </td>
                  <td>
                    {lead.state === 'PENDING' && (
                      <button 
                        onClick={() => markReachedOut(lead.id)}
                        className="btn btn-small"
                      >
                        Mark Reached Out
                      </button>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </main>
  );
}
