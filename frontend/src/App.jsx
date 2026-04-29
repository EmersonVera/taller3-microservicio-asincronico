import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [formData, setFormData] = useState({ nombre: '', email: '' });
  const [status, setStatus] = useState('idle'); // idle, loading, success, error
  const [message, setMessage] = useState('');
  const [responseDetails, setResponseDetails] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setStatus('loading');
    setMessage('');
    setResponseDetails(null);

    try {
      // Usamos ruta relativa porque nginx hará el proxy pass
      const res = await axios.post('/api/clientes/', formData);
      setStatus('success');
      setMessage('¡Cliente creado exitosamente!');
      setResponseDetails(res.data);
      setFormData({ nombre: '', email: '' });
    } catch (err) {
      setStatus('error');
      if (err.response?.data) {
        // Formatear errores de validación de Django
        const errorText = Object.entries(err.response.data)
          .map(([key, val]) => `${key}: ${Array.isArray(val) ? val.join(', ') : val}`)
          .join(' | ');
        setMessage(errorText || 'Error al crear el cliente');
        setResponseDetails(err.response?.data);
      } else {
        setMessage('No se pudo conectar con el servidor.');
      }
    }
  };

  const renderStatusIcon = () => {
    if (status === 'idle') {
      return (
        <div className="w-32 h-32 rounded-full border border-primary-container/20 flex items-center justify-center relative">
          <div className="w-24 h-24 rounded-full border-2 border-dashed border-primary-container/30 animate-[spin_10s_linear_infinite] absolute"></div>
          <span className="material-symbols-outlined text-5xl text-primary-container/40" data-icon="sensors">sensors</span>
        </div>
      );
    }
    if (status === 'loading') {
      return (
        <div className="w-32 h-32 rounded-full border border-primary-container/50 flex items-center justify-center relative">
          <div className="w-24 h-24 rounded-full border-t-2 border-primary-container animate-spin absolute"></div>
          <span className="material-symbols-outlined text-5xl text-primary-container animate-pulse" data-icon="sync">sync</span>
        </div>
      );
    }
    if (status === 'success') {
      return (
        <div className="w-32 h-32 rounded-full border border-secondary-fixed/50 bg-secondary-fixed/10 flex items-center justify-center relative">
          <span className="material-symbols-outlined text-5xl text-secondary-fixed" data-icon="check_circle">check_circle</span>
        </div>
      );
    }
    if (status === 'error') {
      return (
        <div className="w-32 h-32 rounded-full border border-error/50 bg-error/10 flex items-center justify-center relative">
          <span className="material-symbols-outlined text-5xl text-error" data-icon="error">error</span>
        </div>
      );
    }
  };

  const renderStatusText = () => {
    if (status === 'idle') return 'Esperando una acción';
    if (status === 'loading') return 'Procesando Registro...';
    if (status === 'success') return '¡Registro Exitoso!';
    if (status === 'error') return 'Error en el Registro';
  };

  const renderStatusSubtext = () => {
    if (status === 'idle') return null;
    if (status === 'loading') return 'Emitiendo evento CREATE_CLIENT a RabbitMQ...';
    if (status === 'success') {
      return (
        <div className="mt-4 flex flex-col gap-2 text-left w-full max-w-sm mx-auto">
          <div className="bg-surface-container border border-white/5 rounded p-3 text-sm text-on-surface flex items-center shadow-lg">
            <span className="material-symbols-outlined text-secondary-fixed mr-3">star</span>
            <div><strong className="text-secondary-fixed-dim">Puntos:</strong> Inicializados en 0</div>
          </div>
          <div className="bg-surface-container border border-white/5 rounded p-3 text-sm text-on-surface flex items-center shadow-lg">
            <span className="material-symbols-outlined text-secondary-fixed mr-3">local_shipping</span>
            <div><strong className="text-secondary-fixed-dim">Envío:</strong> Paquete de bienvenida pendiente</div>
          </div>
          <div className="bg-surface-container border border-white/5 rounded p-3 text-sm text-on-surface flex items-center shadow-lg">
            <span className="material-symbols-outlined text-secondary-fixed mr-3">mail</span>
            <div><strong className="text-secondary-fixed-dim">Email:</strong> Correo de bienvenida enviado</div>
          </div>
        </div>
      );
    }
    if (status === 'error') return message;
  };

  const renderLogs = () => {
    if (status === 'idle') {
      return (
        <>
          <p>[09:42:11] INFO: auth-service listening on port 8081</p>
          <p>[09:42:15] INFO: mail-relay idle - heartbeats OK</p>
          <p>[09:43:00] WARN: queue_depth &lt; 1% nominal</p>
          <p className="animate-pulse">_</p>
        </>
      );
    }
    if (status === 'loading') {
      return (
        <>
          <p className="text-primary-container">[{new Date().toLocaleTimeString()}] INFO: Client connected</p>
          <p className="text-primary-container animate-pulse">[{new Date().toLocaleTimeString()}] HTTP POST /api/clientes/ ...</p>
        </>
      );
    }
    if (status === 'success') {
      return (
        <>
          <p className="text-secondary-fixed">[{new Date().toLocaleTimeString()}] HTTP 201 Created</p>
          <p className="text-secondary-fixed">[{new Date().toLocaleTimeString()}] Event published to exchange</p>
          <pre className="text-on-surface/80 mt-2 whitespace-pre-wrap">{JSON.stringify(responseDetails, null, 2)}</pre>
        </>
      );
    }
    if (status === 'error') {
      return (
        <>
          <p className="text-error">[{new Date().toLocaleTimeString()}] ERROR: Request failed</p>
          <pre className="text-error/80 mt-2 whitespace-pre-wrap">{JSON.stringify(responseDetails || message, null, 2)}</pre>
        </>
      );
    }
  }

  return (
    <div className="dark min-h-screen bg-background text-on-background font-body-md overflow-hidden flex flex-col items-center justify-center">
      <main className="w-full overflow-y-auto p-8 space-y-stack-lg bg-[#0D1117] flex flex-col items-center justify-center min-h-screen">
        <div className="max-w-7xl w-full mx-auto grid grid-cols-1 lg:grid-cols-2 gap-8 h-fit">
          
          {/* Left Panel: Client Registration */}
          <section className="glass-card rounded-xl p-stack-lg flex flex-col min-h-[500px] z-10">
            <div className="mb-8">
              <div className="flex items-center justify-between mb-2">
                <h2 className="font-h2 text-primary">Nuevo Cliente</h2>
                <span className="font-code text-[11px] text-outline px-2 py-1 bg-surface-container rounded uppercase">Event: CREATE_CLIENT</span>
              </div>
              <p className="text-on-surface-variant text-body-md">Ingresa los datos para registrar un nuevo perfil en la red de microservicios.</p>
            </div>
            
            <form onSubmit={handleSubmit} className="space-y-6 flex-1">
              <div className="space-y-2">
                <label className="font-label-caps text-outline text-[11px] block">NOMBRE COMPLETO</label>
                <input 
                  type="text" 
                  required
                  value={formData.nombre}
                  onChange={(e) => setFormData({ ...formData, nombre: e.target.value })}
                  className="w-full bg-surface-container-lowest border border-white/10 rounded-lg px-4 py-3 text-on-surface placeholder:text-outline/40 focus:border-primary-container focus:ring-2 focus:ring-primary-container/20 transition-all outline-none font-body-lg" 
                  placeholder="Ej. John Doe" 
                />
              </div>
              
              <div className="space-y-2">
                <label className="font-label-caps text-outline text-[11px] block">CORREO ELECTRÓNICO</label>
                <input 
                  type="email" 
                  required
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className="w-full bg-surface-container-lowest border border-white/10 rounded-lg px-4 py-3 text-on-surface placeholder:text-outline/40 focus:border-primary-container focus:ring-2 focus:ring-primary-container/20 transition-all outline-none font-body-lg" 
                  placeholder="john.doe@enterprise.com" 
                />
              </div>
              
              <div className="pt-8">
                <button 
                  type="submit" 
                  disabled={status === 'loading'}
                  className="w-full bg-primary-container text-on-primary-container font-label-caps py-4 rounded-lg flex items-center justify-center gap-3 hover:brightness-110 active:scale-[0.98] transition-all shadow-[0_8px_24px_rgba(94,92,230,0.2)] disabled:opacity-70 disabled:cursor-not-allowed"
                >
                  <span className="material-symbols-outlined" data-icon="rocket_launch">rocket_launch</span>
                  {status === 'loading' ? 'Emitiendo Evento...' : 'Crear y Emitir Evento'}
                </button>
                <p className="mt-4 font-code text-[11px] text-center text-outline/60">Target: rabbitmq://nexus-main-exchange</p>
              </div>
            </form>
          </section>

          {/* Right Panel: System Status */}
          <section className="glass-card rounded-xl p-stack-lg flex flex-col relative overflow-hidden min-h-[500px] z-10">
            <div className="mb-8 flex items-center justify-between">
              <h2 className="font-h2 text-on-surface">Estado del Sistema</h2>
              <div className="flex gap-2">
                <div className={`w-2 h-2 rounded-full ${status === 'loading' ? 'bg-primary-container animate-ping' : 'bg-secondary-fixed animate-pulse'}`}></div>
                <div className="w-2 h-2 rounded-full bg-secondary-fixed/30"></div>
                <div className="w-2 h-2 rounded-full bg-secondary-fixed/30"></div>
              </div>
            </div>
            
            <div className="flex-1 flex flex-col items-center justify-center text-center space-y-6">
              
              <div className="relative transition-all duration-500">
                {renderStatusIcon()}
              </div>
              
              <div className="space-y-2 w-full">
                <h3 className="font-h1 text-2xl text-on-surface">{renderStatusText()}</h3>
                <div className={`${status === 'error' ? 'text-error' : ''}`}>
                  {renderStatusSubtext()}
                </div>
              </div>
              
              <div className="w-full bg-surface-container-low border border-white/5 rounded-lg p-4 text-left overflow-hidden h-32 overflow-y-auto">
                <div className="flex items-center gap-2 mb-3">
                  <span className="material-symbols-outlined text-sm text-secondary-fixed-dim" data-icon="terminal">terminal</span>
                  <span className="font-code text-[11px] text-outline">LATEST_LOG_STREAM</span>
                </div>
                <div className="font-code text-[12px] text-secondary-fixed-dim/70 space-y-1">
                  {renderLogs()}
                </div>
              </div>
            </div>
            
            {/* Decorative elements */}
            <div className="absolute -bottom-12 -right-12 w-48 h-48 bg-primary-container/5 rounded-full blur-3xl -z-10"></div>
            <div className="absolute top-0 right-0 p-4">
              <span className="font-code text-[10px] text-outline/30 select-none">NODE_REDUNDANCY: ACTIVE</span>
            </div>
          </section>

        </div>
      </main>
    </div>
  );
}

export default App;
