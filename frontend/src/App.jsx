import { useEffect, useState } from 'react';
import { Sprout, Leaf, FlaskConical, Upload, AlertCircle } from 'lucide-react';
import api from './api';
import { languages, translate, translateCropResult } from './i18n';
import {
  DEFAULT_FARMER_OPTIONS,
  FarmerCropForm,
  FarmerCropResult,
  FarmerFertilizerForm,
  FarmerFertilizerResult,
  ModeSwitch,
  SymptomCheckerCard,
  SymptomScreenResult,
} from './FarmerPanels';

const nav = [
  ['home', 'Overview'],
  ['crop', 'Crop recommendation'],
  ['disease', 'Disease detection'],
  ['fert', 'Fertilizer guidance'],
  ['history', 'Prediction history'],
];
const DEFAULT_TRAINED_CROPS = [
  'apple', 'banana', 'blackgram', 'chickpea', 'coconut', 'coffee', 'cotton',
  'grapes', 'jute', 'kidneybeans', 'lentil', 'maize', 'mango', 'mothbeans',
  'mungbean', 'muskmelon', 'orange', 'papaya', 'pigeonpeas', 'pomegranate',
  'rice', 'watermelon',
];
const box = 'rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm';

function Field({ label, value, onChange, type = 'number', min = 0, max, t }) {
  return (
    <label className="block text-sm font-medium capitalize text-slate-700">
      {t(label.replaceAll('_', ' '))}
      <input
        className="mt-1 w-full rounded-lg border border-slate-200 p-3"
        type={type}
        min={type === 'number' ? min : undefined}
        max={type === 'number' ? max : undefined}
        step={type === 'number' ? 'any' : undefined}
        value={value}
        onChange={(e) =>
          onChange(
            type === 'text'
              ? e.target.value
              : e.target.value === ''
              ? ''
              : Number(e.target.value)
          )
        }
      />
    </label>
  );
}

const CROP_FIELD_BOUNDS = {
  N: { min: 0, max: 300 },
  P: { min: 0, max: 300 },
  K: { min: 0, max: 300 },
  temperature: { min: -10, max: 60 },
  humidity: { min: 0, max: 100 },
  ph: { min: 0, max: 14 },
  rainfall: { min: 0, max: 1000 },
};

function formatHistorySummary(row, t, language) {
  const r = row?.result || {};
  const lang = language === 'te' ? 'te' : 'en';
  if (r.mode === 'trained_model_farmer_friendly' && r.prediction_name) {
    const nm = r.prediction_name[lang] || r.prediction_name.en;
    const conf = r.confidence_percent != null ? ` (${r.confidence_percent}%)` : '';
    return `${nm}${conf}`;
  }
  if (r.mode === 'trained_model_farmer_friendly' && r.field_plan) {
    const nm = r.crop_name?.[lang] || r.crop || '';
    const ac = r.land_acres != null ? ` · ${r.land_acres} ac` : '';
    return `${nm}${ac} · Urea ${r.field_plan.urea_kg}kg, DAP ${r.field_plan.dap_kg}kg`;
  }
  if (r.mode === 'symptom_screening' && r.friendly_summary) {
    return r.friendly_summary[lang]?.headline || r.friendly_summary.en?.headline || 'Symptom check';
  }
  if (r.prediction) {
    const conf = r.confidence_percent != null ? ` (${r.confidence_percent}%)` : '';
    return `${t(r.prediction)}${conf}`;
  }
  if (r.predicted_class) {
    const conf = r.confidence_percent != null ? ` (${r.confidence_percent}%)` : '';
    const organ = r.organ_type ? `${t(r.organ_type)}: ` : '';
    return `${organ}${t(r.predicted_class)}${conf}`;
  }
  if (r.target_npk) {
    return `${r.crop || ''} · N:${r.target_npk.N} P:${r.target_npk.P} K:${r.target_npk.K}`;
  }
  return r.message || JSON.stringify(r);
}

function App() {
  const [language, setLanguage] = useState('en');
  const [authReady, setAuthReady] = useState(false);
  const [user, setUser] = useState(null);
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState({ full_name: '', email: '', password: '' });
  const [authBusy, setAuthBusy] = useState(false);
  const [authError, setAuthError] = useState('');
  const [authSuccess, setAuthSuccess] = useState('');

  const t = (value) => translate(value, language);

  const [page, setPage] = useState('home');
  const [status, setStatus] = useState('Checking');
  const [result, setResult] = useState(null);
  const [notice, setNotice] = useState('');
  const [history, setHistory] = useState([]);
  const [busy, setBusy] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(null);
  const [uploadFileName, setUploadFileName] = useState('');
  const [scanType, setScanType] = useState('auto');
  const [cropMode, setCropMode] = useState('easy');
  const [fertMode, setFertMode] = useState('easy');
  const [farmerOptions, setFarmerOptions] = useState(DEFAULT_FARMER_OPTIONS);
  const [trainedCrops, setTrainedCrops] = useState(DEFAULT_TRAINED_CROPS);
  const [fert, setFert] = useState({ crop: 'rice', nitrogen: 35, phosphorus: 25, potassium: 30 });
  const [crop, setCrop] = useState({
    N: 90,
    P: 42,
    K: 43,
    temperature: 20.8,
    humidity: 82,
    ph: 6.5,
    rainfall: 202,
  });

  async function refresh() {
    try {
      const r = await api.get('/api/v1/history');
      setHistory(r.data);
    } catch (err) {
      if (err.response?.status === 401) {
        localStorage.removeItem('agri_access_token');
        setUser(null);
        setHistory([]);
      }
    }
  }

  useEffect(() => {
    api.get('/health').then(() => setStatus('Connected')).catch(() => setStatus('Offline'));
    api.get('/api/v1/fertilizer/crops').then((r) => {
      if (Array.isArray(r.data?.crops) && r.data.crops.length > 0) {
        setTrainedCrops(r.data.crops);
      }
    }).catch(() => {});
    api.get('/api/v1/farmer/options').then((r) => {
      if (r.data?.soil_types && r.data?.crops) {
        setFarmerOptions(r.data);
      }
    }).catch(() => {});
    const token = localStorage.getItem('agri_access_token');
    if (!token) {
      setAuthReady(true);
      return;
    }
    api
      .get('/api/v1/auth/me')
      .then((r) => {
        setUser(r.data);
        refresh();
      })
      .catch(() => {
        localStorage.removeItem('agri_access_token');
        setUser(null);
      })
      .finally(() => setAuthReady(true));
  }, []);

  async function submitAuth(e) {
    e.preventDefault();
    setAuthBusy(true);
    setAuthError('');
    setAuthSuccess('');
    try {
      if (authMode === 'register') {
        const payload = authForm;
        await api.post('/api/v1/auth/register', payload);
        setAuthMode('login');
        setAuthForm({ full_name: '', email: payload.email, password: '' });
        setAuthSuccess(t('Account created successfully! Please log in with your email and password.'));
      } else {
        const payload = { email: authForm.email, password: authForm.password };
        const r = await api.post('/api/v1/auth/login', payload);
        localStorage.setItem('agri_access_token', r.data.access_token);
        setUser(r.data.user);
        setAuthReady(true);
        refresh();
      }
    } catch (err) {
      setAuthError(err.response?.data?.detail || 'Unable to authenticate. Please try again.');
    } finally {
      setAuthBusy(false);
    }
  }

  function logout() {
    localStorage.removeItem('agri_access_token');
    setUser(null);
    setHistory([]);
    setResult(null);
    setNotice('');
    setBusy(false);
    setUploadProgress(null);
    setUploadFileName('');
    setPage('home');
    setAuthForm((f) => ({ ...f, password: '' }));
    setAuthSuccess('');
    setAuthError('');
  }

  async function post(path, data) {
    setBusy(true);
    setNotice('');
    setResult(null);
    try {
      const r = await api.post(path, data);
      setResult(r.data);
      refresh();
    } catch (e) {
      setNotice(e.response?.data?.detail || 'API unavailable. Start the Django server and retry.');
    } finally {
      setBusy(false);
    }
  }

  async function disease(file) {
    if (!file) return;
    if (file.type && !['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
      setNotice('Upload a JPEG, PNG or WebP image.');
      return;
    }
    if (file.size > 8 * 1024 * 1024) {
      setNotice('Image must be 8 MB or smaller.');
      return;
    }
    const f = new FormData();
    f.append('file', file);
    f.append('scan_type', scanType);
    setBusy(true);
    setNotice('');
    setResult(null);
    setUploadFileName(file.name);
    setUploadProgress(0);
    try {
      const r = await api.post('/api/v1/predict/disease', f, {
        timeout: 120000,
        onUploadProgress: (e) => {
          const total = e.total || file.size;
          if (total > 0) {
            const pct = Math.min(100, Math.round((e.loaded * 100) / total));
            setUploadProgress(pct);
          }
        },
      });
      setUploadProgress(100);
      setResult(r.data);
      refresh();
    } catch (e) {
      setNotice(e.response?.data?.detail || 'API unavailable. Start the Django server and retry.');
    } finally {
      setBusy(false);
      setUploadProgress(null);
    }
  }

  if (!authReady) return <div className="grid min-h-screen place-items-center text-emerald-800">Loading your account…</div>;
  if (!user)
    return (
      <AuthScreen
        mode={authMode}
        setMode={setAuthMode}
        form={authForm}
        setForm={setAuthForm}
        onSubmit={submitAuth}
        busy={authBusy}
        error={authError}
        setAuthError={setAuthError}
        successMsg={authSuccess}
        setSuccessMsg={setAuthSuccess}
        t={t}
        language={language}
        setLanguage={setLanguage}
      />
    );

  return (
    <div className="min-h-screen lg:flex">
      <aside className="bg-emerald-950 p-6 text-white lg:min-h-screen lg:w-64">
        <div className="mb-8 flex items-center gap-3">
          <Sprout size={30} />
          <div>
            <b className="text-xl">AgriSmart AI</b>
            <p className="text-xs text-emerald-200">Smart farming assistant</p>
          </div>
        </div>
        <p className="mb-3 text-xs uppercase tracking-widest text-emerald-300">Workspace</p>
        {nav.map(([id, label]) => (
          <button
            key={id}
            onClick={() => {
              setPage(id);
              setResult(null);
              setNotice('');
              setUploadProgress(null);
            }}
            className={
              'mb-1 block w-full rounded-xl px-4 py-3 text-left text-sm ' +
              (page === id ? 'bg-emerald-700' : 'text-emerald-100 hover:bg-emerald-900')
            }
          >
            {t(label)}
          </button>
        ))}
        <p className="mt-8 rounded-xl border border-emerald-800 p-3 text-xs text-emerald-200">
          {t('Decision-support only. Verify advice with local agricultural experts.')}
        </p>
      </aside>

      <main className="min-w-0 flex-1 p-5 md:p-9">
        <header className="mb-7 flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="text-sm text-slate-500">{t('Smart Agriculture Platform')}</p>
            <h1 className="text-2xl font-bold">{t(nav.find((x) => x[0] === page)?.[1])}</h1>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <div className="inline-flex rounded-xl border border-emerald-200 bg-white p-0.5 shadow-2xs" role="group" aria-label={t('Farmer language')}>
              {languages.map((l) => (
                <button
                  key={l.code}
                  type="button"
                  onClick={() => setLanguage(l.code)}
                  className={
                    'rounded-lg px-2.5 py-1.5 text-xs font-bold transition-colors ' +
                    (language === l.code
                      ? 'bg-emerald-700 text-white'
                      : 'text-slate-700 hover:bg-emerald-50')
                  }
                >
                  {l.label}
                </button>
              ))}
            </div>
            <span className="rounded-full border bg-white px-3 py-2 text-xs">
              {t('API')}: {t(status)}
            </span>
            <span className="text-sm text-slate-600">{user.full_name}</span>
            <button onClick={logout} className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm">
              {t('Sign out')}
            </button>
          </div>
        </header>

        {notice && (
          <div className="mb-4 flex gap-2 rounded-xl bg-amber-50 p-3 text-sm text-amber-900">
            <AlertCircle size={18} />
            {t(notice)}
          </div>
        )}

        {result && (
          <section className={box + ' mb-5'}>
            <b className="text-lg">{t('Result')}</b>
            <ResultView result={result} language={language} t={t} />
          </section>
        )}

        {page === 'home' && (
          <>
            <div className="mb-6 rounded-3xl bg-gradient-to-r from-emerald-950 to-green-700 p-8 text-white">
              <p className="text-emerald-100">{t('Farming decisions supported by data')}</p>
              <h2 className="mt-2 text-3xl font-bold">{t('Grow smarter with agriculture intelligence.')}</h2>
              <p className="mt-3 max-w-2xl text-emerald-100">
                {language === 'te'
                  ? 'మట్టి రిపోర్ట్ లేదా NPK విలువలు అవసరం లేదు — మీ మట్టి రకం, పంట, భూమి పరిస్థితి లేదా ఆకు ఫోటోతో సులభంగా AI సలహాలు పొందండి.'
                  : 'No soil report or NPK knowledge needed — use simple options like soil type, crop, land condition, symptoms, or a leaf photo.'}
              </p>
            </div>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {[
                [
                  'crop',
                  Sprout,
                  'Crop recommendation',
                  language === 'te'
                    ? 'మీ మట్టి రకం, కాలం, నీటి వసతి ఎంచుకోండి — మట్టి రిపోర్ట్ లేకుండానే ఉత్తమ పంట తెలుసుకోండి.'
                    : 'Choose your soil type, season, and water source — find the best crop with or without a soil report.',
                ],
                [
                  'disease',
                  Leaf,
                  'Disease detection',
                  language === 'te'
                    ? 'ఆకు లేదా పండు ఫోటో అప్‌లోడ్ చేయండి లేదా కనిపించే లక్షణాలను ఎంచుకుని సులభమైన సలహా పొందండి.'
                    : 'Upload a leaf or fruit photo for AI detection, or pick visible plant symptoms for quick guidance.',
                ],
                [
                  'fert',
                  FlaskConical,
                  'Fertilizer guidance',
                  language === 'te'
                    ? 'మీ పంట, పొలం (ఎకరాల్లో), ఆకుల రంగు చెప్పండి — ఎన్ని యూరియా, DAP, పొటాష్ బస్తాలు కావాలో తెలుసుకోండి.'
                    : 'Pick your crop, acres, soil type, and leaf signs — get an easy bag-by-bag fertilizer plan.',
                ],
              ].map(([id, Icon, title, desc]) => (
                <button key={id} onClick={() => setPage(id)} className={box + ' text-left hover:border-emerald-400'}>
                  <Icon className="mb-4 text-emerald-700" />
                  <b>{t(title)}</b>
                  <p className="mt-2 text-sm text-slate-500">{t(desc)}</p>
                  <p className="mt-4 text-sm font-semibold text-emerald-700">{t('Open module →')}</p>
                </button>
              ))}
            </div>
          </>
        )}

        {page === 'crop' && (
          <section className={box}>
            <h2 className="mb-2 text-xl font-bold">{t('Crop recommendation')}</h2>
            <ModeSwitch mode={cropMode} setMode={setCropMode} language={language} />
            {cropMode === 'easy' ? (
              <FarmerCropForm
                options={farmerOptions}
                language={language}
                busy={busy}
                onSubmit={(payload) => post('/api/v1/farmer/predict/crop', payload)}
              />
            ) : (
              <>
                <p className="mb-5 text-sm text-slate-500">
                  {t('Use values from a soil testing report and local weather measurements.')}
                </p>
                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {Object.entries(crop).map(([k, v]) => (
                    <Field
                      key={k}
                      label={k}
                      value={v}
                      min={CROP_FIELD_BOUNDS[k]?.min ?? 0}
                      max={CROP_FIELD_BOUNDS[k]?.max}
                      t={t}
                      onChange={(n) => setCrop({ ...crop, [k]: n })}
                    />
                  ))}
                </div>
                <button
                  disabled={busy}
                  onClick={() => post('/api/v1/predict/crop', crop)}
                  className="mt-5 rounded-xl bg-emerald-700 px-5 py-3 text-white"
                >
                  {busy ? t('Working…') : t('Run trained ML model')}
                </button>
              </>
            )}
          </section>
        )}

        {page === 'disease' && (
          <section className={box}>
            <h2 className="mb-2 text-xl font-bold">{t('Crop & Fruit Disease Screening')}</h2>
            <p className="mb-4 text-sm text-slate-500">
              {t('Upload a clear photo of an affected crop leaf or fruit (JPEG/PNG/WebP, max 8 MB).')}
            </p>
            <div className="mb-4 max-w-xs">
              <label className="block text-sm font-medium text-slate-700">
                {t('Model selection')}
                <select
                  className="mt-1 w-full rounded-lg border border-slate-200 bg-white p-2.5 text-sm"
                  value={scanType}
                  disabled={busy}
                  onChange={(e) => setScanType(e.target.value)}
                >
                  <option value="auto">{t('Auto (Leaf or Fruit)')}</option>
                  <option value="leaf">{t('Crop Leaf (Trained CNN)')}</option>
                  <option value="fruit">{t('Fruit (Trained TFLite)')}</option>
                </select>
              </label>
            </div>
            <label
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                if (!busy) disease(e.dataTransfer.files?.[0]);
              }}
              className={
                'flex flex-col items-center rounded-2xl border-2 border-dashed border-emerald-200 bg-emerald-50 p-10 transition-opacity ' +
                (busy ? 'cursor-not-allowed opacity-60' : 'cursor-pointer hover:border-emerald-400')
              }
            >
              <Upload className="mb-3 text-emerald-700" />
              <b>{t('Select leaf or fruit image')}</b>
              <input
                className="mt-4"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                disabled={busy}
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  e.target.value = '';
                  disease(f);
                }}
              />
            </label>
            {busy && uploadProgress !== null && (
              <div className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50/70 p-4" aria-live="polite">
                <div className="mb-2 flex items-center justify-between gap-2 text-sm font-semibold text-emerald-950">
                  <span className="truncate">
                    {uploadProgress < 100 ? t('Uploading image…') : t('Analyzing image…')}
                    {uploadFileName ? ` (${uploadFileName})` : ''}
                  </span>
                  <span className="shrink-0 rounded-full bg-emerald-700 px-2.5 py-0.5 text-xs font-bold text-white">
                    {uploadProgress}%
                  </span>
                </div>
                <div
                  role="progressbar"
                  aria-label={t('Upload progress')}
                  aria-valuenow={uploadProgress}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  className="h-3 w-full overflow-hidden rounded-full bg-emerald-100"
                >
                  <div
                    className={
                      'h-full rounded-full bg-emerald-600 transition-all duration-200 ' +
                      (uploadProgress === 100 ? 'animate-pulse' : '')
                    }
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
              </div>
            )}
            <p className="mt-4 text-xs text-amber-700">{t('AI screening is not a confirmed diagnosis.')}</p>
            <SymptomCheckerCard
              options={farmerOptions}
              language={language}
              busy={busy}
              onSubmit={(payload) => post('/api/v1/farmer/screen/symptoms', payload)}
            />
          </section>
        )}

        {page === 'fert' && (
          <section className={box}>
            <h2 className="mb-2 text-xl font-bold">{t('Fertilizer guidance')}</h2>
            <ModeSwitch mode={fertMode} setMode={setFertMode} language={language} />
            {fertMode === 'easy' ? (
              <FarmerFertilizerForm
                options={farmerOptions}
                language={language}
                busy={busy}
                onSubmit={(payload) => post('/api/v1/farmer/predict/fertilizer', payload)}
              />
            ) : (
              <>
                <div className="mb-5 rounded-xl bg-emerald-50 p-4 text-xs text-emerald-950 border border-emerald-100 leading-relaxed">
                  💡 <b>{t('Fertilizer guidance')}:</b> {t('Trained fertilizer input guide')}
                </div>
                <div className="grid gap-4 sm:grid-cols-2">
                  <label className="block text-sm font-medium capitalize text-slate-700">
                    {t('Crop Name')}
                    <select
                      className="mt-1 w-full rounded-lg border border-slate-200 bg-white p-3 capitalize"
                      value={fert.crop}
                      onChange={(e) => setFert({ ...fert, crop: e.target.value })}
                    >
                      {trainedCrops.map((c) => (
                        <option key={c} value={c}>
                          {c.charAt(0).toUpperCase() + c.slice(1)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label className="block text-sm font-medium capitalize text-slate-700">
                    {t('Nitrogen (N) kg/ha')}
                    <input
                      className="mt-1 w-full rounded-lg border border-slate-200 p-3"
                      type="number"
                      min={0}
                      step="any"
                      value={fert.nitrogen}
                      onChange={(e) =>
                        setFert({ ...fert, nitrogen: e.target.value === '' ? '' : Number(e.target.value) })
                      }
                    />
                  </label>
                  <label className="block text-sm font-medium capitalize text-slate-700">
                    {t('Phosphorus (P) kg/ha')}
                    <input
                      className="mt-1 w-full rounded-lg border border-slate-200 p-3"
                      type="number"
                      min={0}
                      step="any"
                      value={fert.phosphorus}
                      onChange={(e) =>
                        setFert({ ...fert, phosphorus: e.target.value === '' ? '' : Number(e.target.value) })
                      }
                    />
                  </label>
                  <label className="block text-sm font-medium capitalize text-slate-700">
                    {t('Potassium (K) kg/ha')}
                    <input
                      className="mt-1 w-full rounded-lg border border-slate-200 p-3"
                      type="number"
                      min={0}
                      step="any"
                      value={fert.potassium}
                      onChange={(e) =>
                        setFert({ ...fert, potassium: e.target.value === '' ? '' : Number(e.target.value) })
                      }
                    />
                  </label>
                </div>
                <div className="mt-4 flex flex-wrap items-center gap-3">
                  <button
                    disabled={busy}
                    onClick={() => post('/api/v1/predict/fertilizer', fert)}
                    className="rounded-xl bg-emerald-700 px-6 py-3 font-semibold text-white hover:bg-emerald-800 disabled:opacity-50"
                  >
                    {busy ? t('Working…') : t('Get guidance')}
                  </button>
                  <span className="text-xs text-slate-500">
                    Sample:
                    <button
                      type="button"
                      onClick={() => setFert({ crop: 'rice', nitrogen: 35, phosphorus: 25, potassium: 30 })}
                      className="ml-1 text-emerald-700 underline font-medium"
                    >
                      Rice
                    </button>{' '}
                    ·
                    <button
                      type="button"
                      onClick={() => setFert({ crop: 'maize', nitrogen: 45, phosphorus: 25, potassium: 15 })}
                      className="ml-1 text-emerald-700 underline font-medium"
                    >
                      Maize
                    </button>{' '}
                    ·
                    <button
                      type="button"
                      onClick={() => setFert({ crop: 'cotton', nitrogen: 60, phosphorus: 20, potassium: 12 })}
                      className="ml-1 text-emerald-700 underline font-medium"
                    >
                      Cotton
                    </button>
                  </span>
                </div>
              </>
            )}
          </section>
        )}

        {page === 'history' && (
          <section className={box}>
            <div className="mb-4 flex justify-between">
              <h2 className="text-xl font-bold">{t('Prediction history')}</h2>
              <button onClick={refresh} className="rounded-lg border px-3 py-2 text-sm">
                {t('Refresh')}
              </button>
            </div>
            {history.length === 0 ? (
              <p className="text-sm text-slate-500">{t('No predictions saved yet.')}</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b">
                      <th className="p-2">{t('Module')}</th>
                      <th className="p-2">{t('Result')}</th>
                      <th className="p-2">{t('Date')}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history.map((r) => (
                      <tr className="border-b" key={r.id}>
                        <td className="p-2">{t(r.module)}</td>
                        <td className="max-w-md truncate p-2" title={JSON.stringify(r.result)}>
                          {formatHistorySummary(r, t, language)}
                        </td>
                        <td className="p-2">{r.created_at ? new Date(r.created_at).toLocaleString() : '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        <footer className="mt-8 text-xs text-slate-400">AgriSmart AI · Educational decision support</footer>
      </main>
    </div>
  );
}

function ResultView({ result, language, t }) {
  const tr = translateCropResult(result, language);

  if (result.mode === 'trained_model_farmer_friendly' && result.prediction_name) {
    return <FarmerCropResult result={result} language={language} />;
  }

  if (result.mode === 'trained_model_farmer_friendly' && result.field_plan) {
    return <FarmerFertilizerResult result={result} language={language} />;
  }

  if (result.mode === 'symptom_screening') {
    return <SymptomScreenResult result={result} language={language} />;
  }

  if (result.mode === 'setup_required') {
    return (
      <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-4 text-amber-900">
        <b className="text-base">{t('setup_required')}</b>
        <p className="mt-1 text-sm">{t(result.message)}</p>
      </div>
    );
  }

  if (result.lowest_reported_nutrient || result.advisory) {
    const adv = result.advisory?.[language] || result.advisory?.en;
    const nutrients = [
      {
        key: 'N',
        name: t('Nitrogen (N)'),
        cur: result.entered_npk?.N,
        tar: result.target_npk?.N,
        iqr: result.dataset_iqr_npk?.N,
        def: result.deficits?.N,
      },
      {
        key: 'P',
        name: t('Phosphorus (P)'),
        cur: result.entered_npk?.P,
        tar: result.target_npk?.P,
        iqr: result.dataset_iqr_npk?.P,
        def: result.deficits?.P,
      },
      {
        key: 'K',
        name: t('Potassium (K)'),
        cur: result.entered_npk?.K,
        tar: result.target_npk?.K,
        iqr: result.dataset_iqr_npk?.K,
        def: result.deficits?.K,
      },
    ];

    return (
      <div className="mt-4 space-y-5">
        <div className="rounded-2xl border border-emerald-200 bg-emerald-50/80 p-5 text-emerald-950">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <p className="text-xs font-semibold uppercase tracking-wider text-emerald-700">
                  {t('Fertilizer guidance')}
                </p>
                {result.model_used && (
                  <span className="rounded-full bg-white px-2.5 py-0.5 text-xs font-medium text-slate-600 border border-emerald-200">
                    {result.model_used}
                  </span>
                )}
              </div>
              <h3 className="mt-1 text-2xl font-bold">{adv?.title || `${t('crop')}: ${result.crop}`}</h3>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              {result.soil_suitability_percent !== undefined && (
                <span className="rounded-full bg-white px-3 py-1 text-xs font-semibold text-emerald-900 border border-emerald-200">
                  {t('NPK Suitability')}: {result.soil_suitability_percent}%
                </span>
              )}
              {result.lowest_reported_nutrient && (
                <div className="rounded-full bg-emerald-700 px-4 py-1.5 text-xs font-bold text-white shadow-xs">
                  {t('Most Deficient Nutrient')}: {t(result.lowest_reported_nutrient)}
                </div>
              )}
            </div>
          </div>
          {adv?.status_summary && (
            <p className="mt-3 text-sm text-slate-700 leading-relaxed">{adv.status_summary}</p>
          )}
          {!adv && result.observation && (
            <p className="mt-3 text-sm text-slate-700 leading-relaxed">{result.observation}</p>
          )}
        </div>

        {result.entered_npk && (
          <div>
            <h4 className="text-sm font-bold uppercase tracking-wider text-slate-700">
              {t('Soil Nutrient Deficit Analysis')}
            </h4>
            <div className="mt-2 grid gap-3 sm:grid-cols-3">
              {nutrients.map((n) => (
                <div key={n.key} className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs">
                  <div className="flex items-center justify-between">
                    <b className="text-base text-slate-800">{n.name}</b>
                    <span
                      className={
                        'rounded-md px-2 py-0.5 text-xs font-bold ' +
                        (n.def > 0 ? 'bg-rose-100 text-rose-700' : 'bg-emerald-100 text-emerald-700')
                      }
                    >
                      {n.def > 0 ? `-${n.def} kg/ha` : t('Optimal / Sufficient')}
                    </span>
                  </div>
                  <div className="mt-3 space-y-1.5 text-xs text-slate-600">
                    <div className="flex justify-between">
                      <span>{t('Current Soil')}:</span>
                      <span className="font-semibold text-slate-800">{n.cur} kg/ha</span>
                    </div>
                    <div className="flex justify-between">
                      <span>{t('Trained Dataset Target')}:</span>
                      <span className="font-semibold text-slate-800">{n.tar} kg/ha</span>
                    </div>
                    {n.iqr && (
                      <div className="flex justify-between">
                        <span>{t('Dataset Range (IQR)')}:</span>
                        <span className="font-medium text-slate-600">
                          {n.iqr.p25}–{n.iqr.p75} kg/ha
                        </span>
                      </div>
                    )}
                    <div className="flex justify-between pt-1 border-t border-slate-100 font-bold">
                      <span className={n.def > 0 ? 'text-rose-600' : 'text-emerald-600'}>{t('Deficit')}:</span>
                      <span className={n.def > 0 ? 'text-rose-600' : 'text-emerald-600'}>{n.def} kg/ha</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {adv?.fertilizers_needed && (
          <div>
            <h4 className="text-sm font-bold uppercase tracking-wider text-slate-700">
              {t('Commercial Fertilizers Required')}
            </h4>
            <div className="mt-2 grid gap-3 sm:grid-cols-3">
              {adv.fertilizers_needed.map((f, i) => (
                <div
                  key={i}
                  className="rounded-xl border border-emerald-100 bg-gradient-to-br from-white to-emerald-50/50 p-4 shadow-2xs"
                >
                  <p className="text-xs font-bold text-emerald-800 uppercase tracking-wide">{f.name}</p>
                  <p className="mt-2 text-base font-extrabold text-emerald-950">{f.amount}</p>
                  <p className="mt-2 text-xs text-slate-600 leading-snug">{f.note}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {adv?.application_schedule && (
          <div>
            <h4 className="text-sm font-bold uppercase tracking-wider text-slate-700">
              {t('Split Application Schedule')}
            </h4>
            <div className="mt-2 space-y-2">
              {adv.application_schedule.map((s, i) => (
                <div key={i} className="flex gap-3 rounded-xl border border-slate-200 bg-white p-3.5 shadow-2xs">
                  <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-emerald-700 text-xs font-bold text-white">
                    {i + 1}
                  </div>
                  <div>
                    <b className="text-sm text-slate-900">{s.stage}</b>
                    <p className="mt-1 text-xs text-slate-700 leading-relaxed">{s.action}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {adv?.organic_and_micronutrient_tips && (
          <div className="rounded-xl border border-amber-200 bg-amber-50/60 p-4">
            <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-amber-900">
              <span>🌾</span> {t('Organic & Micronutrient Tips')}
            </p>
            <p className="mt-1.5 text-xs text-amber-950 leading-relaxed">{adv.organic_and_micronutrient_tips}</p>
          </div>
        )}

        <p className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs text-slate-600">
          {adv?.safety_disclaimer || t(result.guidance)}
        </p>
      </div>
    );
  }

  if (result.predicted_class) {
    const adv = result.treatment?.[language] || result.treatment?.en;
    const isHealthy = result.predicted_class.toLowerCase().includes('healthy');
    const organIcon = result.organ_type === 'Fruit' ? '🍎' : '🌿';
    return (
      <div className="mt-4 space-y-4">
        <div
          className={
            'rounded-2xl border p-5 ' +
            (isHealthy ? 'border-emerald-200 bg-emerald-50 text-emerald-950' : 'border-rose-200 bg-rose-50/70 text-slate-900')
          }
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  {t('Crop & Fruit Disease Screening')}
                </p>
                {result.organ_type && (
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-bold text-slate-700 border border-slate-200">
                    {organIcon} {t(result.organ_type)}
                  </span>
                )}
                {result.crop && (
                  <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-bold text-emerald-800 border border-emerald-200">
                    {t(result.crop)}
                  </span>
                )}
                {result.model_used && (
                  <span className="rounded-full bg-white px-2.5 py-0.5 text-xs font-medium text-slate-600 border border-slate-200">
                    {result.model_used}
                  </span>
                )}
              </div>
              <h3 className="mt-1 text-2xl font-bold">{adv?.disease_name || t(result.predicted_class)}</h3>
            </div>
            <div className="flex items-center gap-2">
              <span
                className={
                  'rounded-full px-3 py-1 text-xs font-bold ' +
                  (isHealthy ? 'bg-emerald-200 text-emerald-800' : 'bg-rose-200 text-rose-800')
                }
              >
                {adv?.severity ? `${t('Severity')}: ${adv.severity}` : t('predicted_class')}
              </span>
              <span className="rounded-full bg-white px-3 py-1 text-xs font-semibold text-slate-700 shadow-xs">
                {t('Confidence')}: {result.confidence_percent}%
              </span>
            </div>
          </div>
        </div>

        {adv && (
          <div className="space-y-3">
            <h4 className="text-base font-bold text-slate-900">{t('Treatment & Cure Recommendations')}</h4>
            <div className="grid gap-3 md:grid-cols-2">
              <div className="rounded-xl border border-rose-100 bg-white p-4 shadow-2xs">
                <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-rose-700">
                  <span>🧪</span> {t('Chemical Pesticide / Fungicide')}
                </p>
                <p className="mt-2 text-sm text-slate-800">{adv.chemical_control}</p>
              </div>

              <div className="rounded-xl border border-emerald-100 bg-white p-4 shadow-2xs">
                <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-700">
                  <span>🌿</span> {t('Organic & Biological Remedy')}
                </p>
                <p className="mt-2 text-sm text-slate-800">{adv.organic_control}</p>
              </div>

              <div className="rounded-xl border border-amber-100 bg-white p-4 shadow-2xs">
                <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-amber-700">
                  <span>🌱</span> {t('Fertilizer & Nutrient Guidance')}
                </p>
                <p className="mt-2 text-sm text-slate-800">{adv.fertilizer_management}</p>
              </div>

              <div className="rounded-xl border border-sky-100 bg-white p-4 shadow-2xs">
                <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-sky-700">
                  <span>💧</span> {t('How to Apply & Spray Instructions')}
                </p>
                <p className="mt-2 text-sm text-slate-800">{adv.application_instructions}</p>
              </div>
            </div>

            {adv.preventive_measures && (
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-700">
                  <span>🛡️</span> {t('Preventive Measures')}
                </p>
                <p className="mt-2 text-sm text-slate-700">{adv.preventive_measures}</p>
              </div>
            )}
          </div>
        )}

        {result.disclaimer && (
          <p className="rounded-xl bg-amber-50 p-3 text-xs text-amber-900 border border-amber-200">
            {t(result.disclaimer)}
          </p>
        )}
      </div>
    );
  }

  if (result.prediction) {
    return (
      <div className="mt-4 rounded-xl border border-emerald-100 bg-emerald-50 p-4">
        <p className="text-xs uppercase text-emerald-700">{t('Crop recommendation')}</p>
        <h3 className="text-2xl font-bold text-emerald-950">{t(result.prediction)}</h3>
        {result.confidence_percent !== null && result.confidence_percent !== undefined && (
          <p className="mt-1 text-sm text-slate-600">
            {t('confidence_percent')}: {result.confidence_percent}%
          </p>
        )}
        {result.mode && <p className="mt-1 text-xs text-slate-500">{t(result.mode)}</p>}
      </div>
    );
  }

  return <pre className="mt-3 overflow-auto whitespace-pre-wrap text-sm">{JSON.stringify(tr, null, 2)}</pre>;
}

function AuthScreen({
  mode,
  setMode,
  form,
  setForm,
  onSubmit,
  busy,
  error,
  setAuthError,
  successMsg,
  setSuccessMsg,
  t,
  language,
  setLanguage,
}) {
  const register = mode === 'register';
  const input =
    'mt-1 w-full rounded-xl border border-slate-200 p-3 outline-none focus:border-emerald-600 font-medium text-slate-800 transition-colors';

  const switchMode = (newMode) => {
    setMode(newMode);
    if (setAuthError) setAuthError('');
    if (setSuccessMsg) setSuccessMsg('');
  };

  return (
    <main className="grid min-h-screen place-items-center bg-emerald-50/70 p-4">
      <section className="w-full max-w-md rounded-3xl border border-emerald-100 bg-white p-7 shadow-xl">
        <div className="mb-6 flex items-center justify-between">
          <div className="flex items-center gap-3 text-emerald-800">
            <Sprout size={34} />
            <div>
              <h1 className="text-2xl font-black tracking-tight">AgriSmart AI</h1>
              <p className="text-xs text-slate-500 font-medium">{t('Smart farming assistant')}</p>
            </div>
          </div>
          <select
            aria-label={t('Farmer language')}
            className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 shadow-2xs"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
          >
            {languages.map((l) => (
              <option key={l.code} value={l.code}>
                {l.label}
              </option>
            ))}
          </select>
        </div>

        <div className="mb-6 grid grid-cols-2 gap-1 rounded-2xl bg-slate-100 p-1">
          <button
            type="button"
            onClick={() => switchMode('login')}
            className={`rounded-xl py-2.5 text-sm font-bold transition-all ${
              !register ? 'bg-white text-emerald-800 shadow-sm' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            🔑 {t('Log in')}
          </button>
          <button
            type="button"
            onClick={() => switchMode('register')}
            className={`rounded-xl py-2.5 text-sm font-bold transition-all ${
              register ? 'bg-white text-emerald-800 shadow-sm' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            ✨ {t('Create account')}
          </button>
        </div>

        <h2 className="text-xl font-bold text-slate-900">{t(register ? 'Create farmer account' : 'Welcome back')}</h2>
        <p className="mt-1 text-xs text-slate-500">
          {t(
            register
              ? 'Register to save and view your own farming predictions.'
              : 'Log in to access your farming dashboard and saved history.'
          )}
        </p>

        {successMsg && (
          <div className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-3.5 text-xs font-semibold text-emerald-900 flex items-start gap-2 shadow-2xs">
            <span className="text-sm">✅</span>
            <span className="leading-relaxed">{successMsg}</span>
          </div>
        )}

        {error && (
          <div
            role="alert"
            className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3.5 text-xs font-semibold text-rose-700 flex items-start gap-2 shadow-2xs"
          >
            <span className="text-sm">⚠️</span>
            <span className="leading-relaxed">{error}</span>
          </div>
        )}

        <form onSubmit={onSubmit} className="mt-5 space-y-4">
          {register && (
            <label className="block text-sm font-medium text-slate-700">
              {t('Full name')}
              <input
                required
                minLength={2}
                maxLength={120}
                autoComplete="name"
                placeholder="e.g. Surendra"
                className={input}
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            </label>
          )}

          <label className="block text-sm font-medium text-slate-700">
            {t('Email address')}
            <input
              required
              type="email"
              autoComplete="email"
              placeholder="name@example.com"
              className={input}
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
            />
          </label>

          <label className="block text-sm font-medium text-slate-700">
            {t('Password')}
            <input
              required
              minLength={register ? 8 : 1}
              maxLength={128}
              type="password"
              autoComplete={register ? 'new-password' : 'current-password'}
              placeholder="••••••••"
              className={input}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
            />
            {register && (
              <span className="mt-1 block text-xs text-slate-500 font-medium">
                ℹ️ {t('Use at least 8 characters.')}
              </span>
            )}
          </label>

          <button
            type="submit"
            disabled={busy}
            className="mt-2 w-full rounded-xl bg-emerald-700 px-4 py-3.5 font-bold text-white shadow-sm hover:bg-emerald-800 disabled:opacity-60 transition-colors"
          >
            {busy ? t('Please wait…') : t(register ? 'Create account' : 'Log in')}
          </button>
        </form>

        <p className="mt-6 text-center text-xs text-slate-600">
          {t(register ? 'Already have an account?' : 'New to AgriSmart AI?')}{' '}
          <button
            type="button"
            className="font-bold text-emerald-700 underline hover:text-emerald-900 ml-1"
            onClick={() => switchMode(register ? 'login' : 'register')}
          >
            {t(register ? 'Log in' : 'Create account')}
          </button>
        </p>

        <p className="mt-4 text-center text-xs text-slate-400">
          🔒 {t('Your prediction history is private to your account.')}
        </p>
      </section>
    </main>
  );
}

export default App;
