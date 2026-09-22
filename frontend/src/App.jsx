import { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import { 
  FaShieldAlt, 
  FaEnvelope, 
  FaCommentAlt, 
  FaLink, 
  FaCheckCircle, 
  FaExclamationTriangle, 
  FaBug, 
  FaSpinner,
  FaFileAlt,
  FaPlus,
  FaTrash,
  FaPaperPlane,
  FaBars,
  FaUser,
  FaRobot,
  FaChevronLeft
} from 'react-icons/fa'
import './App.css'

// Buat instance axios dengan base URL yang mengarah ke backend FastAPI
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 30000,
})

const createNewSession = () => {
  const newId = `session-${Date.now()}`
  return {
    id: newId,
    title: 'Percakapan Baru',
    messages: [
      {
        id: `msg-${Date.now()}-welcome`,
        role: 'assistant',
        type: 'welcome-form',
        content: 'Halo! Saya adalah EduPhish Chatbot. Silakan pilih jenis pesan yang ingin dianalisis (Email, SMS, atau URL) dan masukkan teks/alamatnya di bawah ini.'
      }
    ]
  }
}

function App() {
  // --- State Manajemen ---
  const [sessions, setSessions] = useState(() => {
    const saved = localStorage.getItem('eduphish_sessions')
    if (saved) {
      try {
        const parsed = JSON.parse(saved)
        if (parsed && parsed.length > 0) return parsed
      } catch (e) {
        console.error('Gagal memuat sesi chat:', e)
      }
    }
    return [createNewSession()]
  })

  const [activeSessionId, setActiveSessionId] = useState(() => {
    const saved = localStorage.getItem('eduphish_active_session_id')
    return saved || sessions[0]?.id
  })

  const [isSidebarOpen, setIsSidebarOpen] = useState(true)
  const [activeFormTab, setActiveFormTab] = useState('email') // email | sms | url
  const [formContent, setFormContent] = useState('')
  const [chatInput, setChatInput] = useState('')
  
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [isChatLoading, setIsChatLoading] = useState(false)
  const [error, setError] = useState(null)

  const chatEndRef = useRef(null)

  // --- Sync ke LocalStorage ---
  useEffect(() => {
    localStorage.setItem('eduphish_sessions', JSON.stringify(sessions))
  }, [sessions])

  useEffect(() => {
    if (activeSessionId) {
      localStorage.setItem('eduphish_active_session_id', activeSessionId)
    }
  }, [activeSessionId])

  // --- Auto scroll ke chat paling bawah ---
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [sessions, activeSessionId, isAnalyzing, isChatLoading])

  const activeSession = sessions.find(s => s.id === activeSessionId) || sessions[0]

  // --- Buat Chat Baru ---
  const handleNewChat = () => {
    const newSession = createNewSession()
    setSessions(prev => [newSession, ...prev])
    setActiveSessionId(newSession.id)
    setFormContent('')
    setChatInput('')
    setError(null)
  }

  // --- Hapus Sesi Chat ---
  const handleDeleteSession = (sessionId, e) => {
    e.stopPropagation()
    const updated = sessions.filter(s => s.id !== sessionId)
    if (updated.length === 0) {
      const newSession = createNewSession()
      setSessions([newSession])
      setActiveSessionId(newSession.id)
      setError(null)
    } else {
      setSessions(updated)
      if (activeSessionId === sessionId) {
        setActiveSessionId(updated[0].id)
        setError(null)
      }
    }
  }

  // --- Analisis Phishing Awal ---
  const handleAnalyzeSubmit = async (e) => {
    e.preventDefault()
    if (!formContent.trim() || isAnalyzing) return

    const selectedMode = activeFormTab
    const textToAnalyze = formContent.trim()

    setIsAnalyzing(true)
    setError(null)

    // Tambah pesan user ke list
    const userMsg = {
      id: `msg-${Date.now()}-user-init`,
      role: 'user',
      type: 'text',
      content: `Menganalisis ${selectedMode.toUpperCase()}:\n\n${textToAnalyze}`
    }

    // Update session secara lokal
    const updatedMessages = [...activeSession.messages, userMsg]
    setSessions(prev => prev.map(s => {
      if (s.id === activeSessionId) {
        return {
          ...s,
          title: `Analisis ${selectedMode.toUpperCase()}`,
          messages: updatedMessages
        }
      }
      return s
    }))

    try {
      const response = await api.post('/api/analyze', {
        mode: selectedMode,
        content: textToAnalyze
      })

      const botAnalysisMsg = {
        id: `msg-${Date.now()}-bot-analysis`,
        role: 'assistant',
        type: 'analysis',
        content: response.data.explanation,
        analysisResult: {
          classification: response.data.classification,
          confidence_score: response.data.confidence_score,
          explanation_grok: response.data.explanation_grok || response.data.explanation,
          explanation_local: response.data.explanation_local || '',
          indicators: response.data.indicators,
          retrieved_contexts: response.data.retrieved_contexts,
          ml_prediction: response.data.ml_prediction,
          ml_confidence: response.data.ml_confidence
        }
      }

      setSessions(prev => prev.map(s => {
        if (s.id === activeSessionId) {
          return {
            ...s,
            title: `Analisis ${selectedMode.toUpperCase()} - ${response.data.classification.toUpperCase()}`,
            messages: [...updatedMessages, botAnalysisMsg]
          }
        }
        return s
      }))
      setFormContent('')
    } catch (err) {
      console.error(err)
      setError(
        err.response?.data?.detail || 
        'Gagal menghubungi server backend. Pastikan server FastAPI Anda sudah berjalan.'
      )
      // Hapus pesan user jika gagal agar user bisa coba lagi
      setSessions(prev => prev.map(s => {
        if (s.id === activeSessionId) {
          return { ...s, messages: s.messages.filter(m => m.id !== userMsg.id) }
        }
        return s
      }))
    } finally {
      setIsAnalyzing(false)
    }
  }

  // --- Tanya Jawab Chat Lanjutan ---
  const handleSendChat = async (e) => {
    e.preventDefault()
    if (!chatInput.trim() || isChatLoading || isAnalyzing) return

    const question = chatInput.trim()
    setChatInput('')
    setIsChatLoading(true)
    setError(null)

    const userFollowUpMsg = {
      id: `msg-${Date.now()}-user-followup`,
      role: 'user',
      type: 'text',
      content: question
    }

    const updatedMessages = [...activeSession.messages, userFollowUpMsg]

    // Update ui lokal dulu
    setSessions(prev => prev.map(s => {
      if (s.id === activeSessionId) {
        return { ...s, messages: updatedMessages }
      }
      return s
    }))

    try {
      // Siapkan payload request, buang welcome form untuk dikirim ke API
      const apiMessages = updatedMessages
        .filter(m => m.type !== 'welcome-form')
        .map(m => ({
          role: m.role,
          content: m.content
        }))

      const response = await api.post('/api/chat', {
        messages: apiMessages
      })

      const botReplyMsg = {
        id: `msg-${Date.now()}-bot-reply`,
        role: 'assistant',
        type: 'text',
        content: response.data.content,
        retrieved_contexts: response.data.retrieved_contexts
      }

      setSessions(prev => prev.map(s => {
        if (s.id === activeSessionId) {
          return { ...s, messages: [...updatedMessages, botReplyMsg] }
        }
        return s
      }))
    } catch (err) {
      console.error(err)
      setError(
        err.response?.data?.detail || 
        'Gagal mengirimkan pesan chat. Silakan periksa koneksi backend Anda.'
      )
      // Hapus pesan user dari history agar bisa di-retry
      setSessions(prev => prev.map(s => {
        if (s.id === activeSessionId) {
          return { ...s, messages: s.messages.filter(m => m.id !== userFollowUpMsg.id) }
        }
        return s
      }))
    } finally {
      setIsChatLoading(false)
    }
  }

  // Helper render ikon tab
  const renderTabIcon = (tab) => {
    switch(tab) {
      case 'email': return <FaEnvelope />
      case 'sms': return <FaCommentAlt />
      case 'url': return <FaLink />
      default: return null
    }
  }

  // Helper render badge klasifikasi
  const renderBadge = (classification) => {
    const cleanClassification = classification.toLowerCase()
    switch(cleanClassification) {
      case 'aman':
        return (
          <div className="classification-badge badge-aman animate-fade-in">
            <FaCheckCircle /> Aman
          </div>
        )
      case 'mencurigakan':
        return (
          <div className="classification-badge badge-mencurigakan animate-fade-in">
            <FaExclamationTriangle /> Mencurigakan
          </div>
        )
      case 'phishing':
        return (
          <div className="classification-badge badge-phishing animate-fade-in">
            <FaBug /> Phishing
          </div>
        )
      default:
        return (
          <div className="classification-badge badge-mencurigakan animate-fade-in">
            <FaExclamationTriangle /> {classification}
          </div>
        )
    }
  }

  // Cek apakah analisis awal sudah selesai di sesi ini
  const hasCompletedAnalysis = activeSession.messages.some(m => m.type === 'analysis')

  return (
    <div className={`app-layout ${isSidebarOpen ? 'sidebar-visible' : 'sidebar-hidden'}`}>
      
      {/* SIDEBAR NAVIGASI (GEMINI-STYLE) */}
      <aside className="sidebar glass-panel">
        <div className="sidebar-header">
          <div className="logo-section">
            <FaShieldAlt className="shield-icon" />
            <h1 className="logo-title">EduPhish</h1>
          </div>
          <button 
            className="toggle-sidebar-btn" 
            onClick={() => setIsSidebarOpen(false)}
            title="Sembunyikan Sidebar"
          >
            <FaChevronLeft />
          </button>
        </div>

        {/* Tombol New Chat */}
        <button className="new-chat-btn" onClick={handleNewChat}>
          <FaPlus />
          <span>Chat Baru</span>
        </button>

        {/* Daftar Riwayat Percakapan */}
        <div className="chat-history">
          <h3 className="history-label">Percakapan Terbaru</h3>
          <div className="history-list">
            {sessions.map((session) => (
              <div
                key={session.id}
                className={`history-item ${activeSessionId === session.id ? 'active' : ''}`}
                onClick={() => {
                  setActiveSessionId(session.id)
                  setError(null)
                }}
              >
                <FaCommentAlt className="item-icon" />
                <span className="item-title" title={session.title}>{session.title}</span>
                <button
                  className="delete-session-btn"
                  onClick={(e) => handleDeleteSession(session.id, e)}
                  title="Hapus Percakapan"
                >
                  <FaTrash />
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Info Footer Sidebar */}
        <div className="sidebar-footer">
          <div className="rag-status">
            <span className="status-dot"></span>
            <span>RAG Online Aktif</span>
          </div>
          <div className="sidebar-credits">
            EduPhish © {new Date().getFullYear()}
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT AREA */}
      <main className="chat-main-area">
        
        {/* TOP NAVBAR (JIKA SIDEBAR COLLAPSED) */}
        <header className="chat-navbar glass-panel">
          {!isSidebarOpen && (
            <button 
              className="menu-toggle-btn" 
              onClick={() => setIsSidebarOpen(true)}
              title="Tampilkan Sidebar"
            >
              <FaBars />
              <span className="nav-logo">EduPhish</span>
            </button>
          )}
          <div className="nav-header-info">
            <h2>Asisten Deteksi Phishing</h2>
          </div>
        </header>

        {/* CHAT THREAD VIEW */}
        <section className="chat-feed-container">
          <div className="chat-feed-inner">
            
            {activeSession.messages.map((message) => {
              const isBot = message.role === 'assistant'
              
              // Case 1: Tampilkan welcome form
              if (message.type === 'welcome-form') {
                return (
                  <div key={message.id} className="welcome-section animate-fade-in">
                    <div className="gemini-greeting">
                      <h2 className="gradient-text">Halo! Ada pesan mencurigakan yang ingin Anda deteksi?</h2>
                      <p>Saya dapat menganalisis indikasi phishing pada Email, SMS/WhatsApp, maupun tautan URL secara cerdas menggunakan basis pengetahuan keamanan siber.</p>
                    </div>

                    {/* Form Analisis Phishing Card */}
                    <div className="form-card-container glass-panel">
                      <div className="tab-navigation">
                        {['email', 'sms', 'url'].map((tab) => (
                          <button
                            key={tab}
                            className={`tab-btn ${activeFormTab === tab ? 'active' : ''}`}
                            onClick={() => {
                              setActiveFormTab(tab)
                              setError(null)
                            }}
                          >
                            {renderTabIcon(tab)}
                            <span>{tab.toUpperCase()}</span>
                          </button>
                        ))}
                      </div>

                      <form onSubmit={handleAnalyzeSubmit}>
                        <div className="textarea-container">
                          <label className="input-label">
                            {activeFormTab === 'email' && 'Konten / Teks Lengkap Email:'}
                            {activeFormTab === 'sms' && 'Teks Pesan SMS / WhatsApp:'}
                            {activeFormTab === 'url' && 'Alamat URL / Tautan Link:'}
                          </label>

                          {activeFormTab === 'url' ? (
                            <input
                              type="text"
                              className="input-field"
                              placeholder="Contoh: http://www.faceb00k-login.com"
                              value={formContent}
                              onChange={(e) => setFormContent(e.target.value)}
                              disabled={isAnalyzing}
                              required
                            />
                          ) : (
                            <textarea
                              className="input-textarea"
                              placeholder={
                                activeFormTab === 'email'
                                  ? 'Tempelkan subjek dan isi email lengkap di sini...'
                                  : 'Tempelkan teks pesan singkat SMS atau WhatsApp di sini...'
                              }
                              value={formContent}
                              onChange={(e) => setFormContent(e.target.value)}
                              disabled={isAnalyzing}
                              required
                            />
                          )}
                        </div>

                        <button
                          type="submit"
                          className="analyze-btn"
                          disabled={isAnalyzing || !formContent.trim()}
                        >
                          {isAnalyzing ? (
                            <>
                              <FaSpinner className="spinner" />
                              <span>Menganalisis...</span>
                            </>
                          ) : (
                            'Analisis Sekarang'
                          )}
                        </button>
                      </form>
                    </div>
                  </div>
                )
              }

              // Case 2: Tampilkan pesan teks biasa (User / Bot)
              return (
                <div key={message.id} className={`chat-row ${isBot ? 'row-bot' : 'row-user'} animate-fade-in`}>
                  <div className="avatar-holder">
                    {isBot ? (
                      <div className="avatar bot-avatar">
                        <FaShieldAlt />
                      </div>
                    ) : (
                      <div className="avatar user-avatar">
                        <FaUser />
                      </div>
                    )}
                  </div>
                  
                  <div className="message-content-wrapper">
                    <div className="message-sender-name">
                      {isBot ? 'EduPhish Bot' : 'Anda'}
                    </div>
                    
                    <div className="message-bubble">
                      
                      {/* RENDER ANALISIS PHISHING */}
                      {message.type === 'analysis' && message.analysisResult && (
                        <div className="analysis-result-box">
                          <div className="result-header">
                            {renderBadge(message.analysisResult.classification)}
                            
                            <div className="confidence-container">
                              <div className="confidence-header">
                                <span>Confidence Score</span>
                                <span>{(message.analysisResult.confidence_score * 100).toFixed(0)}%</span>
                              </div>
                              <div className="confidence-bar-bg">
                                <div 
                                  className="confidence-bar-fill" 
                                  style={{ 
                                    width: `${message.analysisResult.confidence_score * 100}%`,
                                    backgroundColor: 
                                      message.analysisResult.classification === 'aman' ? 'var(--safe)' :
                                      message.analysisResult.classification === 'mencurigakan' ? 'var(--suspicious)' : 'var(--phishing)'
                                  }}
                                ></div>
                              </div>
                            </div>
                          </div>

                          {/* Prediksi Model ML Klasik Lokal */}
                          {message.analysisResult.ml_prediction && message.analysisResult.ml_prediction !== "Tidak Tersedia" && (
                            <div className="ml-prediction-banner" style={{ marginTop: '0.75rem', padding: '0.6rem 0.8rem', backgroundColor: 'rgba(138, 43, 226, 0.1)', border: '1px solid rgba(138, 43, 226, 0.3)', borderRadius: '6px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                              <span style={{ fontSize: '0.85rem', fontWeight: 'bold', color: 'var(--text-color)', display: 'flex', alignItems: 'center' }}>
                                <FaRobot style={{ marginRight: '0.5rem', color: 'var(--primary-color)', fontSize: '1rem' }} />
                                Prediksi Model ML Internal: 
                                <span style={{ marginLeft: '0.5rem', color: 'var(--primary-color)' }}>{message.analysisResult.ml_prediction}</span>
                              </span>
                              <span style={{ fontSize: '0.8rem', fontWeight: 'bold', backgroundColor: 'var(--primary-color)', color: 'white', padding: '3px 8px', borderRadius: '12px' }}>
                                {message.analysisResult.ml_confidence}% Yakin
                              </span>
                            </div>
                          )}

                          {/* Indikator Terdeteksi */}
                          {message.analysisResult.indicators && message.analysisResult.indicators.length > 0 && (
                            <div className="indicators-section">
                              <h4 className="section-title">Indikator Ancaman Ditemukan:</h4>
                              <div className="indicators-list">
                                {message.analysisResult.indicators.map((ind, idx) => (
                                  <span key={idx} className="indicator-tag">
                                    <FaExclamationTriangle />
                                    {ind}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Dual Explanation Side-by-Side Grid (Grok API vs Local Qwen 1.8b) */}
                          <div className="dual-explanation-container">
                            {/* Panel Kiri: Grok API */}
                            <div className="explanation-card card-grok">
                              <div className="card-source-header header-grok">
                                <span className="source-icon">⚡</span>
                                <span className="source-title">Penjelasan API Grok (Cloud AI)</span>
                              </div>
                              <div className="markdown-body card-body-content">
                                <ReactMarkdown>
                                  {message.analysisResult.explanation_grok || message.content}
                                </ReactMarkdown>
                              </div>
                            </div>

                            {/* Panel Kanan: Local Qwen 1.8b */}
                            <div className="explanation-card card-local">
                              <div className="card-source-header header-local">
                                <span className="source-icon">💻</span>
                                <span className="source-title">Penjelasan Qwen 1.8b (Model Lokal)</span>
                              </div>
                              <div className="markdown-body card-body-content">
                                <ReactMarkdown>
                                  {message.analysisResult.explanation_local || 'Memuat penjelasan dari model lokal...'}
                                </ReactMarkdown>
                              </div>
                            </div>
                          </div>
                        </div>
                      )}

                      {/* Teks Pesan Markdown untuk Pesan Chat Biasa */}
                      {message.type !== 'analysis' && (
                        <div className="markdown-body">
                          <ReactMarkdown>{message.content}</ReactMarkdown>
                        </div>
                      )}

                      {/* Referensi Dokumen RAG */}
                      {(message.retrieved_contexts || message.analysisResult?.retrieved_contexts) && 
                       (message.retrieved_contexts || message.analysisResult.retrieved_contexts).length > 0 && (
                        <div className="references-section" style={{ marginTop: '1rem', padding: '1rem', backgroundColor: 'var(--bg-card)', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                          <h4 className="section-title" style={{ fontSize: '0.9rem', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-muted)' }}>
                            <FaFileAlt />
                            Hasil jawaban diambil dari Referensi Basis Pengetahuan (RAG):
                          </h4>
                          <div className="reference-list" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                            {(message.retrieved_contexts || message.analysisResult.retrieved_contexts).slice(0, 3).map((ctx, idx) => (
                              <div key={idx} className="reference-item" style={{ fontSize: '0.85rem', fontStyle: 'italic', paddingLeft: '10px', borderLeft: '3px solid var(--primary-color)' }}>
                                "{ctx.length > 250 ? ctx.substring(0, 250) + '...' : ctx}"
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )
            })}

            {/* ERROR ALERT */}
            {error && (
              <div className="chat-error-alert animate-fade-in">
                <FaExclamationTriangle />
                <div>
                  <strong>Terjadi Kesalahan:</strong> {error}
                </div>
              </div>
            )}

            {/* LOADING / TYPING SHIMMER EFFECT ALA GEMINI */}
            {(isAnalyzing || isChatLoading) && (
              <div className="chat-row row-bot animate-fade-in">
                <div className="avatar-holder">
                  <div className="avatar bot-avatar">
                    <FaShieldAlt />
                  </div>
                </div>
                <div className="message-content-wrapper">
                  <div className="message-sender-name">EduPhish Bot</div>
                  <div className="gemini-shimmer-loader">
                    <div className="shimmer-line line-1"></div>
                    <div className="shimmer-line line-2"></div>
                    <div className="shimmer-line line-3"></div>
                  </div>
                </div>
              </div>
            )}

            <div ref={chatEndRef} />
          </div>
        </section>

        {/* BOTTOM INPUT CHAT AREA (ROUNDED PILL PILL CHATBOX) */}
        <footer className="chat-input-area-sticky glass-panel">
          <form onSubmit={handleSendChat} className="chat-input-form">
            <input
              type="text"
              className="chat-input-field"
              placeholder={
                hasCompletedAnalysis
                  ? "Tanyakan sesuatu tentang hasil analisis atau keamanan siber..."
                  : "Selesaikan analisis pesan terlebih dahulu di atas..."
              }
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              disabled={!hasCompletedAnalysis || isChatLoading || isAnalyzing}
            />
            <button
              type="submit"
              className="chat-submit-btn"
              disabled={!chatInput.trim() || !hasCompletedAnalysis || isChatLoading || isAnalyzing}
              title="Kirim Pesan"
            >
              <FaPaperPlane />
            </button>
          </form>
          <div className="chat-footer-disclaimer">
            EduPhish dapat membuat kesalahan. Harap verifikasi kembali informasi penting secara mandiri.
          </div>
        </footer>

      </main>
    </div>
  )
}

export default App
