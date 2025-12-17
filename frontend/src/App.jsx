import { useState, useEffect } from 'react'
import ChatInterface from './components/ChatInterface'

function App() {
    const [darkMode, setDarkMode] = useState(false)

    // Apply dark mode to document
    useEffect(() => {
        if (darkMode) {
            document.documentElement.classList.add('dark')
        } else {
            document.documentElement.classList.remove('dark')
        }
    }, [darkMode])

    return (
        <div className="min-h-screen bg-gray-50 dark:bg-slate-900 transition-colors duration-300">
            <ChatInterface darkMode={darkMode} setDarkMode={setDarkMode} />
        </div>
    )
}

export default App
