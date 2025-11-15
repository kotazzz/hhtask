import React from "react";
import type { Route } from "./+types/profile";

export function meta({}: Route.MetaArgs) {
  return [{ title: "Profile — HHTask" }];
}

type Profile = {
  username: string;
  email?: string | null;
};

const STORAGE_KEY = "hhtask.profile";

function loadProfile(): Profile {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return { username: "octocat", email: "octocat@example.com" };
    return JSON.parse(raw);
  } catch (e) {
    return { username: "octocat", email: "octocat@example.com" };
  }
}

function saveProfile(p: Profile) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(p));
  } catch {}
}

export default function ProfileRoute() {
  const [profile, setProfile] = React.useState<Profile>(() => loadProfile());
  const [editing, setEditing] = React.useState(false);
  const [form, setForm] = React.useState<Profile>(profile);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    setForm(profile);
  }, [profile]);

  function startEdit() {
    setForm(profile);
    setEditing(true);
    setError(null);
  }

  function cancel() {
    setEditing(false);
    setError(null);
  }

  function submit(e?: React.FormEvent) {
    e?.preventDefault();
    if (!form.username || form.username.trim().length < 3) {
      setError("Username must be at least 3 characters");
      return;
    }
    const next = { username: form.username.trim(), email: form.email?.trim() || null };
    setProfile(next);
    saveProfile(next);
    setEditing(false);
  }

  return (
    <section className="max-w-2xl mx-auto">
      <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-6 bg-white dark:bg-gray-900 shadow-sm">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 bg-gradient-to-br from-gray-200 to-gray-300 dark:from-gray-800 dark:to-gray-700 rounded-full flex items-center justify-center text-2xl font-semibold text-gray-700 dark:text-gray-200">
            {profile.username?.[0]?.toUpperCase() ?? "U"}
          </div>
          <div>
            <h2 className="text-xl font-medium">{profile.username}</h2>
            <p className="text-sm text-gray-500 dark:text-gray-400">{profile.email ?? "— no email set —"}</p>
          </div>
          <div className="ml-auto">
            {!editing ? (
              <button onClick={startEdit} className="px-3 py-1 rounded-md border border-gray-300 dark:border-gray-700 text-sm">
                Edit profile
              </button>
            ) : null}
          </div>
        </div>

        {editing && (
          <form onSubmit={submit} className="mt-6 space-y-4">
            <div>
              <label className="block text-sm font-medium mb-1">Username</label>
              <input
                value={form.username}
                onChange={(e) => setForm({ ...form, username: e.target.value })}
                className="w-full rounded-md border border-gray-200 dark:border-gray-700 px-3 py-2 bg-white dark:bg-gray-800"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Email (optional)</label>
              <input
                value={form.email ?? ""}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="w-full rounded-md border border-gray-200 dark:border-gray-700 px-3 py-2 bg-white dark:bg-gray-800"
              />
            </div>

            {error && <p className="text-sm text-red-600">{error}</p>}

            <div className="flex gap-3">
              <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-md text-sm">
                Save
              </button>
              <button type="button" onClick={cancel} className="px-4 py-2 border rounded-md text-sm">
                Cancel
              </button>
            </div>
          </form>
        )}
      </div>
    </section>
  );
}
