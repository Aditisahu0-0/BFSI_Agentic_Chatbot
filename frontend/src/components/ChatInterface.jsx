import { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import { Send, Upload, Download, Sun, Moon, Loader2, Shield } from 'lucide-react'
import DevPanel from './DevPanel'

const API_URL = 'http://localhost:8000'

function ChatInterface({ darkMode, setDarkMode }) {
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [sessionId] = useState(() => `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`)
    const [isLoading, setIsLoading] = useState(false)
    const [actionRequired, setActionRequired] = useState(null)
    const [currentStage, setCurrentStage] = useState('greeting')
    const [uploadingFile, setUploadingFile] = useState(false)
    const [sanctionLetterFile, setSanctionLetterFile] = useState(null)
    const [devMode, setDevMode] = useState(false)
    const [isDevPanelOpen, setIsDevPanelOpen] = useState(false)

    const messagesEndRef = useRef(null)
    const fileInputRef = useRef(null)

    // Auto-scroll to bottom
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }

    useEffect(() => {
        scrollToBottom()
    }, [messages])

    // Check Dev Mode status on load
    useEffect(() => {
        axios.get(`${API_URL}/dev-mode`)
            .then(res => setDevMode(res.data.dev_mode))
            .catch(err => console.error("Failed to fetch dev mode", err))
    }, [])

    const toggleDevMode = async () => {
        try {
            const res = await axios.post(`${API_URL}/dev-mode`, { enabled: !devMode })
            setDevMode(res.data.dev_mode)
            // Add system message to chat
            const msg = {
                role: 'agent',
                content: `🛠️ **Developer Mode is now ${res.data.dev_mode ? 'ENABLED' : 'DISABLED'}**\n\n${res.data.dev_mode ? '• AI API Calls are bypassed\n• Mock data "Rajesh Kumar" will be used\n• Upload ANY ID/Salary Slip to verify' : '• System is running in LIVE AI mode\n• Valid files required'}`,
                images: res.data.dev_mode ? [
                    { src: '/demo-assets/demopancard.jpg', label: 'Demo PAN' },
                    { src: '/demo-assets/demoadharcard.png', label: 'Demo Aadhaar' }
                ] : null
            }
            setMessages(prev => [...prev, msg])
        } catch (error) {
            console.error("Failed to toggle dev mode", error)
        }
    }

    // Initial greeting message
    useEffect(() => {
        const greeting = {
            role: 'agent',
            content: 'Hello! Welcome to Tata Capital. I\'m your AI assistant here to help you with personal loans. How can I assist you today?'
        }
        setMessages([greeting])
    }, [])

    // Send message to backend
    const sendMessage = async (text) => {
        if (!text.trim()) return

        // Add user message to UI
        const userMessage = {
            role: 'user',
            content: text
        }
        setMessages(prev => [...prev, userMessage])
        setInput('')
        setIsLoading(true)

        try {
            const response = await axios.post(`${API_URL}/chat`, {
                user_message: text,
                session_id: sessionId
            })

            const { agent_response, current_stage, action_required, session_data } = response.data

            // Add agent response to UI
            const agentMessage = {
                role: 'agent',
                content: agent_response
            }
            setMessages(prev => [...prev, agentMessage])

            // Update state
            setCurrentStage(current_stage)
            setActionRequired(action_required)

            // If sanction letter is ready
            if (action_required === 'download' && session_data?.sanction_letter) {
                setSanctionLetterFile(session_data.sanction_letter)
            }

        } catch (error) {
            console.error('Error sending message:', error)
            const errorMessage = {
                role: 'agent',
                content: 'I apologize, but I\'m having trouble connecting to the server. Please try again.'
            }
            setMessages(prev => [...prev, errorMessage])
        } finally {
            setIsLoading(false)
        }
    }

    // Handle file upload
    const handleFileUpload = async (event, docType = 'salary_slip') => {
        const file = event.target.files[0]
        if (!file) return

        setUploadingFile(true)

        const formData = new FormData()
        formData.append('file', file)
        formData.append('session_id', sessionId)
        formData.append('doc_type', docType)

        try {
            const response = await axios.post(`${API_URL}/upload`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            })

            // Add confirmation message
            const confirmationMessage = {
                role: 'agent',
                content: `✅ ${response.data.message}. Let me process this...`
            }
            setMessages(prev => [...prev, confirmationMessage])

            // Trigger next step in conversation
            setTimeout(() => {
                let followUp = 'I have uploaded my salary slip'
                if (docType === 'pan') followUp = 'I have uploaded my PAN card'
                if (docType === 'aadhaar') followUp = 'I have uploaded my Aadhaar card'
                if (docType === 'video') followUp = 'I have uploaded my KYC video'

                sendMessage(followUp)
            }, 1000)

        } catch (error) {
            console.error('Error uploading file:', error)
            const errorMessage = {
                role: 'agent',
                content: error.response?.data?.detail || 'Failed to upload file. Please try again.'
            }
            setMessages(prev => [...prev, errorMessage])
        } finally {
            setUploadingFile(false)
            event.target.value = '' // Reset file input
        }
    }

    // Handle download
    const handleDownload = () => {
        if (sanctionLetterFile) {
            window.open(`${API_URL}/download/${sanctionLetterFile}`, '_blank')
        }
    }

    // Handle Enter key
    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            sendMessage(input)
        }
    }

    return (
        <div className="flex flex-col h-screen w-full bg-tata-gradient dark:bg-tata-gradient-dark font-sans selection:bg-tata-yellow-200 dark:selection:bg-tata-blue-900 transition-colors duration-500">
            {/* Header */}
            <header className="bg-tata-header dark:bg-none dark:bg-tata-dark shadow-lg sticky top-0 z-10 border-b border-white/10 dark:border-white/5 transition-all duration-300">
                <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
                    <div className="flex items-center gap-4 group cursor-pointer">
                        <div className="w-11 h-11 bg-white dark:bg-white/10 text-tata-blue-800 dark:text-white rounded-xl shadow-lg flex items-center justify-center transform transition-transform group-hover:scale-105">
                            <span className="font-display font-bold text-xl tracking-tight">TC</span>
                        </div>
                        <div>
                            <h1 className="text-xl font-display font-bold text-white tracking-tight hover:text-tata-yellow-400 transition-colors">
                                Tata Capital
                            </h1>
                            <p className="text-xs font-medium text-tata-blue-200 tracking-wide uppercase">AI Loan Assistant</p>
                        </div>
                    </div>

                    <div className="flex items-center gap-3">
                        {/* Dev Mode Toggle group */}
                        <div className="flex items-center mr-2 shadow-sm rounded-lg overflow-hidden border border-white/20 bg-white/10 backdrop-blur-sm">
                            <button
                                onClick={toggleDevMode}
                                className={`px-4 py-2 flex items-center gap-2 transition-all duration-300 ${devMode
                                    ? 'bg-tata-yellow-500 text-tata-blue-900 font-bold'
                                    : 'bg-transparent text-tata-blue-100 hover:bg-white/10'
                                    }`}
                                title={devMode ? "Disable Developer Mode" : "Enable Developer Mode"}
                            >
                                <Shield className={`w-4 h-4 ${devMode ? 'fill-current animate-pulse-slow' : ''}`} />
                                <span className="text-xs tracking-wide hidden sm:inline uppercase font-bold">
                                    {devMode ? 'Dev Mode: ON' : 'Dev Mode: OFF'}
                                </span>
                            </button>

                            {/* Guide Button */}
                            {devMode && (
                                <button
                                    onClick={() => setIsDevPanelOpen(true)}
                                    className="px-4 py-2 bg-white text-tata-blue-800 hover:bg-gray-100 transition-colors text-xs font-bold uppercase tracking-wider"
                                    title="Open Hackathon Demo Guide"
                                >
                                    Guide
                                </button>
                            )}
                        </div>

                        {/* Theme Toggle */}
                        <button
                            onClick={() => setDarkMode(!darkMode)}
                            className="p-2.5 rounded-xl bg-white/10 text-white hover:bg-white/20 border border-white/10 transition-all hover:scale-105 active:scale-95"
                            aria-label="Toggle theme"
                        >
                            {darkMode ? (
                                <Sun className="w-5 h-5 text-tata-yellow-400" />
                            ) : (
                                <Moon className="w-5 h-5" />
                            )}
                        </button>
                    </div>
                </div>

                {/* Stage Indicator */}
                <div className="max-w-5xl mx-auto px-6 pb-4">
                    <div className="flex items-center gap-2 text-xs overflow-x-auto no-scrollbar">
                        <div className={`px-4 py-1.5 rounded-full font-medium shadow-sm transition-all duration-300 border backdrop-blur-sm ${currentStage === 'greeting' ? 'bg-white/20 text-white border-white/30' :
                            currentStage === 'negotiation' ? 'bg-tata-yellow-500/20 text-tata-yellow-200 border-tata-yellow-500/30' :
                                'bg-white/10 text-tata-blue-200 border-white/10'
                            }`}>
                            <span className="uppercase tracking-wider opacity-70 mr-1.5 border-r border-current pr-1.5">Stage</span>
                            {currentStage.charAt(0).toUpperCase() + currentStage.slice(1)}
                        </div>
                    </div>
                </div>
            </header>

            {/* Chat Messages */}
            <div className="flex-1 overflow-y-auto px-4 py-6 scroll-smooth">
                <div className="max-w-3xl mx-auto space-y-6">
                    {messages.map((message, index) => (
                        <div
                            key={index}
                            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} animate-slide-up`}
                            style={{ animationDelay: `${index * 50}ms` }}
                        >
                            <div
                                className={`max-w-[85%] rounded-2xl px-6 py-4 shadow-sm relative group transition-all duration-300 ${message.role === 'user'
                                    ? 'bg-gradient-to-br from-tata-blue-600 to-tata-blue-700 text-white rounded-br-sm shadow-tata-blue-600/20 shadow-lg'
                                    : 'bg-white dark:bg-[#45434F] text-slate-700 dark:text-gray-100 rounded-bl-sm border border-slate-100 dark:border-white/10 shadow-card'
                                    }`}
                            >
                                <p className="whitespace-pre-wrap leading-relaxed text-[15px]">{message.content}</p>

                                {/* Render Attached Images if any */}
                                {message.images && (
                                    <div className="mt-4 grid grid-cols-2 gap-3">
                                        {message.images.map((img, i) => (
                                            <div key={i} className="relative group/img cursor-pointer overflow-hidden rounded-lg shadow-sm border border-slate-200 dark:border-slate-600">
                                                <div className="aspect-video bg-slate-100 dark:bg-slate-900 overflow-hidden">
                                                    <img
                                                        src={img.src}
                                                        alt={img.label}
                                                        className="w-full h-full object-cover transform transition-transform duration-500 group-hover/img:scale-110"
                                                    />
                                                </div>
                                                <div className="absolute bottom-0 inset-x-0 bg-black/60 backdrop-blur-sm p-1.5 opacity-0 group-hover/img:opacity-100 transition-opacity">
                                                    <p className="text-[10px] text-center text-white font-medium tracking-wide">{img.label}</p>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </div>
                    ))}

                    {/* Loading Indicator */}
                    {isLoading && (
                        <div className="flex justify-start animate-fade-in">
                            <div className="bg-white dark:bg-slate-800 rounded-2xl rounded-bl-sm px-5 py-4 border border-slate-100 dark:border-slate-700 shadow-card">
                                <div className="flex gap-1.5">
                                    <div className="w-2 h-2 bg-tata-blue-400 rounded-full typing-dot"></div>
                                    <div className="w-2 h-2 bg-tata-blue-500 rounded-full typing-dot" style={{ animationDelay: '0.15s' }}></div>
                                    <div className="w-2 h-2 bg-tata-blue-600 rounded-full typing-dot" style={{ animationDelay: '0.3s' }}></div>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Action Buttons Container */}
                    <div className="flex flex-col gap-4 items-center animate-fade-in">
                        {actionRequired === 'upload' && !uploadingFile && (
                            <button
                                onClick={() => fileInputRef.current?.click()}
                                className="group relative flex items-center gap-3 px-8 py-3.5 bg-gradient-to-r from-tata-orange-500 to-tata-orange-600 hover:from-tata-orange-600 hover:to-tata-orange-700 text-white rounded-xl font-semibold transition-all shadow-lg shadow-tata-orange-500/30 hover:shadow-tata-orange-500/40 hover:-translate-y-0.5 hover:scale-105"
                            >
                                <Upload className="w-5 h-5" />
                                <span>Upload Salary Slip</span>
                                <input
                                    ref={fileInputRef}
                                    type="file"
                                    accept=".pdf,.jpg,.jpeg,.png"
                                    onChange={(e) => handleFileUpload(e, 'salary_slip')}
                                    className="hidden"
                                />
                            </button>
                        )}

                        {actionRequired === 'upload_pan' && !uploadingFile && (
                            <button
                                onClick={() => document.getElementById('pan-upload').click()}
                                className="group flex items-center gap-3 px-8 py-3.5 bg-gradient-to-r from-tata-blue-600 to-tata-blue-700 text-white rounded-xl font-semibold transition-all shadow-lg shadow-tata-blue-600/30 hover:shadow-tata-blue-600/40 hover:-translate-y-0.5"
                            >
                                <Upload className="w-5 h-5 group-hover:animate-bounce" />
                                Upload PAN Card
                                <input id="pan-upload" type="file" accept=".jpg,.jpeg,.png" onChange={(e) => handleFileUpload(e, 'pan')} className="hidden" />
                            </button>
                        )}

                        {actionRequired === 'upload_aadhaar' && !uploadingFile && (
                            <button
                                onClick={() => document.getElementById('aadhaar-upload').click()}
                                className="group flex items-center gap-3 px-8 py-3.5 bg-gradient-to-r from-tata-blue-600 to-tata-blue-700 text-white rounded-xl font-semibold transition-all shadow-lg shadow-tata-blue-600/30 hover:shadow-tata-blue-600/40 hover:-translate-y-0.5"
                            >
                                <Upload className="w-5 h-5 group-hover:animate-bounce" />
                                Upload Aadhaar Card
                                <input id="aadhaar-upload" type="file" accept=".jpg,.jpeg,.png" onChange={(e) => handleFileUpload(e, 'aadhaar')} className="hidden" />
                            </button>
                        )}

                        {actionRequired === 'upload_video' && !uploadingFile && (
                            <div className="flex flex-col items-center gap-3">
                                <div className="text-sm font-medium text-slate-500 dark:text-slate-400 bg-slate-100 dark:bg-slate-800 px-3 py-1 rounded-full">
                                    Turn head LEFT & RIGHT slowly
                                </div>
                                <button
                                    onClick={() => document.getElementById('video-upload').click()}
                                    className="group flex items-center gap-3 px-8 py-3.5 bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-xl font-semibold transition-all shadow-lg shadow-purple-600/30 hover:shadow-purple-600/40 hover:-translate-y-0.5"
                                >
                                    <Upload className="w-5 h-5" />
                                    Upload Liveness Video
                                    <input id="video-upload" type="file" accept="video/*" capture="user" onChange={(e) => handleFileUpload(e, 'video')} className="hidden" />
                                </button>
                            </div>
                        )}

                        {uploadingFile && (
                            <div className="flex items-center gap-3 px-8 py-3 bg-white dark:bg-slate-800 border border-tata-blue-100 dark:border-slate-700 text-tata-blue-700 dark:text-tata-blue-300 rounded-xl shadow-card animate-pulse">
                                <Loader2 className="w-5 h-5 animate-spin" />
                                <span className="font-medium">Verifying Document AI...</span>
                            </div>
                        )}

                        {actionRequired === 'download' && sanctionLetterFile && (
                            <button
                                onClick={handleDownload}
                                className="group flex items-center gap-3 px-8 py-3.5 bg-gradient-to-r from-emerald-600 to-emerald-700 text-white rounded-xl font-semibold transition-all shadow-lg shadow-emerald-600/30 hover:shadow-emerald-600/40 hover:-translate-y-0.5 hover:scale-105"
                            >
                                <Download className="w-5 h-5 group-hover:animate-bounce" />
                                Download Sanction Letter
                            </button>
                        )}
                    </div>
                    <div ref={messagesEndRef} className="h-4" />
                </div>
            </div>

            {/* Input Area - Added 'group' to handle hover effects on container */}
            <div className="bg-white/80 dark:bg-tata-dark/95 backdrop-blur-xl border-t border-tata-blue-100/50 dark:border-white/5 p-6 shadow-[0_-4px_20px_-4px_rgba(0,0,0,0.05)] relative z-20">
                {/* Shiny Top Edge */}
                <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-tata-blue-300/50 dark:via-white/20 to-transparent opacity-50"></div>

                <div className="max-w-3xl mx-auto flex gap-4">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyPress={handleKeyPress}
                        placeholder="Type your message..."
                        className="flex-1 px-5 py-4 bg-white dark:bg-[#45434F]/50 text-slate-800 dark:text-white border border-slate-200 dark:border-white/10 rounded-2xl focus:outline-none focus:ring-2 focus:ring-tata-yellow-400/50 focus:border-tata-yellow-400 focus:shadow-[0_0_15px_-3px_rgba(219,228,34,0.2)] transition-all shadow-inner text-[15px] placeholder:text-slate-400 dark:placeholder:text-gray-400"
                        disabled={isLoading}
                    />
                    <button
                        onClick={() => sendMessage(input)}
                        disabled={isLoading || !input.trim()}
                        className="px-6 py-4 bg-gradient-to-r from-tata-blue-600 to-tata-blue-700 hover:from-tata-blue-700 hover:to-tata-blue-800 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-2xl font-bold transition-all flex items-center gap-2 shadow-lg shadow-tata-blue-600/20 hover:shadow-tata-blue-600/40 hover:-translate-y-0.5 active:translate-y-0"
                    >
                        <Send className="w-5 h-5" />
                        <span className="hidden sm:inline">Send</span>
                    </button>
                </div>
                <p className="text-[10px] text-slate-400 dark:text-zinc-500 mt-3 text-center font-medium uppercase tracking-widest opacity-70">
                    Trusted by 10 Million+ Indians • Session: {sessionId.slice(-8)}
                </p>
            </div>

            {/* Hackathon Guide Side Panel */}
            <DevPanel isOpen={isDevPanelOpen} onClose={() => setIsDevPanelOpen(false)} />
        </div>
    )
}

export default ChatInterface
