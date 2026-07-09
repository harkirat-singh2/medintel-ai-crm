import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { setCredentials } from '../features/authSlice';
import { ThemeToggle } from '../components/ThemeToggle';
import { Eye, EyeOff, Loader2, Lock, Mail, User } from 'lucide-react';

export const AuthPage: React.FC = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    const baseUrl = 'http://127.0.0.1:8000/api/v1';

    try {
      if (isLogin) {
        // OAuth2 Password form requires x-www-form-urlencoded format
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const response = await fetch(`${baseUrl}/auth/token`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
          },
          body: formData.toString(),
        });

        const parseError = async (res: Response, defaultMsg: string) => {
          try {
            const errData = await res.json();
            if (errData && errData.detail) {
              if (typeof errData.detail === 'string') return errData.detail;
              if (Array.isArray(errData.detail)) {
                return errData.detail.map((d: any) => `${d.loc[d.loc.length - 1]}: ${d.msg}`).join(', ');
              }
              return JSON.stringify(errData.detail);
            }
          } catch {}
          return defaultMsg;
        };

        if (!response.ok) {
          const errMsg = await parseError(response, 'Authentication failed');
          throw new Error(errMsg);
        }

        const data = await response.json();

        // Retrieve user details using token
        const meResponse = await fetch(`${baseUrl}/auth/me`, {
          headers: {
            'Authorization': `Bearer ${data.access_token}`,
          },
        });

        if (!meResponse.ok) {
          throw new Error('Failed to load profile');
        }

        const meData = await meResponse.json();
        
        dispatch(setCredentials({
          token: data.access_token,
          user: {
            id: meData.id,
            username: meData.username,
            email: meData.email,
          }
        }));
        navigate('/', { replace: true });

      } else {
        // Simple client side validation to fail fast
        if (username.length < 3) throw new Error('Username must be at least 3 characters');
        if (password.length < 6) throw new Error('Password must be at least 6 characters');
        if (!email.includes('@')) throw new Error('Invalid email address format');

        // Register API expects JSON payload
        const response = await fetch(`${baseUrl}/auth/register`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ username, email, password }),
        });

        if (!response.ok) {
          const parseError = async (res: Response, defaultMsg: string) => {
            try {
              const errData = await res.json();
              if (errData && errData.detail) {
                if (typeof errData.detail === 'string') return errData.detail;
                if (Array.isArray(errData.detail)) {
                  return errData.detail.map((d: any) => `${d.loc[d.loc.length - 1]}: ${d.msg}`).join(', ');
                }
                return JSON.stringify(errData.detail);
              }
            } catch {}
            return defaultMsg;
          };
          const errMsg = await parseError(response, 'Registration failed');
          throw new Error(errMsg);
        }

        // Auto login on successful registration
        setIsLogin(true);
        setPassword('');
        setError('Account created successfully! Please log in.');
      }
    } catch (err: any) {
      setError(err.message || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-dark-950 p-4 transition-colors duration-200 relative overflow-hidden">
      
      {/* Background blobs */}
      <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-blue-400/10 dark:bg-blue-600/5 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-20%] right-[-10%] w-[50%] h-[50%] bg-indigo-400/10 dark:bg-indigo-600/5 rounded-full blur-[120px] pointer-events-none" />

      {/* Theme Toggle Button */}
      <div className="absolute top-4 right-4">
        <ThemeToggle />
      </div>

      {/* Main card */}
      <div className="w-full max-w-md bg-white/75 dark:bg-dark-900/75 backdrop-blur-xl border border-slate-200/50 dark:border-slate-800/50 rounded-2xl p-8 shadow-xl transition-all duration-200">
        
        <div className="text-center space-y-2 mb-8">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white font-extrabold text-xl shadow-lg shadow-blue-500/25 mx-auto mb-4">
            M
          </div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-white">
            {isLogin ? 'Welcome back' : 'Create an account'}
          </h2>
          <p className="text-sm text-slate-500">
            {isLogin ? 'Log in to manage your medical CRM' : 'Register to start logging doctor interactions'}
          </p>
        </div>

        {error && (
          <div className={`p-3.5 rounded-xl text-xs font-semibold mb-6 border ${
            error.includes('successfully')
              ? 'bg-emerald-50 dark:bg-emerald-950/20 border-emerald-100 dark:border-emerald-900/30 text-emerald-700 dark:text-emerald-400'
              : 'bg-rose-50 dark:bg-rose-950/20 border-rose-100 dark:border-rose-900/30 text-rose-700 dark:text-rose-400'
          }`}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Username</label>
            <div className="relative">
              <User className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
              <input
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="representative_john"
                className="w-full pl-11 pr-4 py-2.5 rounded-xl border border-slate-200/80 dark:border-slate-800 bg-white/50 dark:bg-dark-950/50 dark:text-white placeholder-slate-400 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none text-sm transition-all"
              />
            </div>
          </div>

          {!isLogin && (
            <div className="space-y-1.5 animate-fadeIn">
              <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Email Address</label>
              <div className="relative">
                <Mail className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="john.doe@medintel.ai"
                  className="w-full pl-11 pr-4 py-2.5 rounded-xl border border-slate-200/80 dark:border-slate-800 bg-white/50 dark:bg-dark-950/50 dark:text-white placeholder-slate-400 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none text-sm transition-all"
                />
              </div>
            </div>
          )}

          <div className="space-y-1.5">
            <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Password</label>
            <div className="relative">
              <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
              <input
                type={showPassword ? 'text' : 'password'}
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full pl-11 pr-11 py-2.5 rounded-xl border border-slate-200/80 dark:border-slate-800 bg-white/50 dark:bg-dark-950/50 dark:text-white placeholder-slate-400 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none text-sm transition-all"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300"
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold py-3 rounded-xl shadow-lg shadow-blue-500/20 active:scale-[0.98] transition-all flex items-center justify-center space-x-2 text-sm mt-6"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <span>{isLogin ? 'Log In' : 'Sign Up'}</span>
            )}
          </button>
        </form>

        <div className="text-center mt-6">
          <button
            onClick={() => {
              setIsLogin(!isLogin);
              setError(null);
            }}
            className="text-xs font-semibold text-indigo-500 hover:text-indigo-600 transition-colors"
          >
            {isLogin ? "Don't have an account? Sign up" : 'Already have an account? Log in'}
          </button>
        </div>

      </div>
    </div>
  );
};
export default AuthPage;
