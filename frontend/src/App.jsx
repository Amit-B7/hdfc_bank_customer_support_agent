import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { supabase } from './lib/supabase'

function App() {
  const [message, setMessage] = useState('')
  const [user, setUser] = useState(null)
  const [messages, setMessages] = useState([])
  const [apiError, setApiError] = useState(null)
  const [isLoading, setIsLoading] = useState(false)

  const messagesEndRef = useRef(null)
  const textareaRef = useRef(null)

  // Grow the input box with its content (CSS max-height caps it)
  useLayoutEffect(() => {
    const box = textareaRef.current
    if (!box) return

    box.style.height = 'auto'
    box.style.height = `${box.scrollHeight}px`
    box.style.overflowY =
      box.scrollHeight > box.clientHeight ? 'auto' : 'hidden'
  }, [message, user])

  // Type anywhere: move focus to the input box
  useEffect(() => {
    if (!user) return

    textareaRef.current?.focus()

    const focusInput = (e) => {
      // Leave other fields alone
      if (e.target.closest?.('input, textarea, select, [contenteditable="true"]')) return
      // Space should still press a focused button or link
      if (e.key === ' ' && e.target.closest?.('button, a')) return

      const isPaste =
        (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'v'
      const isTyping =
        e.key.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey

      if (isPaste || isTyping) textareaRef.current?.focus()
    }

    window.addEventListener('keydown', focusInput)
    return () => window.removeEventListener('keydown', focusInput)
  }, [user?.id])

  // Authentication session
  useEffect(() => {
    const getSession = async () => {
      const { data: { session } } =
        await supabase.auth.getSession()

      setUser(session?.user ?? null)
    }

    getSession()

    const { data: { subscription } } =
      supabase.auth.onAuthStateChange((event, session) => {
        setUser(session?.user ?? null)
      })

    return () => subscription.unsubscribe()
  }, [])

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: isLoading ? 'auto' : 'smooth'
    })
  }, [messages, isLoading])

  // Google login
  const signInWithGoogle = async () => {
    const { error } = await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: {
        redirectTo: 'http://localhost:5173/'
      }
    })

    if (error) setApiError(error.message)
  }

  // Logout
  const signOut = async () => {
    await supabase.auth.signOut()
    setMessages([])
    setApiError(null)
  }

  // Send message
  const sendMessage = async () => {
    const userMessage = message.trim()

    if (!userMessage || isLoading) return

    // Show the message immediately and clear the box
    const userEntry = { role: 'user', content: userMessage }
    setMessages(prev => [...prev, userEntry])
    setMessage('')
    setApiError(null)
    setIsLoading(true)

    // The reply bubble is added when the first token arrives
    const assistantId = crypto.randomUUID()

    // If the request fails, remove the bubbles and give the text back
    const undoSend = (errorText) => {
      setMessages(prev =>
        prev.filter(m => m !== userEntry && m.id !== assistantId)
      )
      setMessage(current => current || userMessage)
      setApiError(errorText)
    }

    try {
      const { data: { session } } =
        await supabase.auth.getSession()

      if (!session) {
        undoSend('Please login first.')
        return
      }

      const response = await fetch(
        'http://127.0.0.1:8000/chat/stream',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${session.access_token}`
          },
          body: JSON.stringify({
            message: userMessage
          })
        }
      )

      if (response.status === 401) {
        await supabase.auth.signOut()
        undoSend('Session expired. Please login again.')
        return
      }

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(
          errorData.detail || `HTTP Error: ${response.status}`
        )
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let answer = ''
      let finished = false

      const showAnswer = () => {
        const content = answer

        setMessages(prev => {
          // The chat was cleared (logout) while streaming
          if (!prev.includes(userEntry)) return prev

          return [
            ...prev.filter(m => m.id !== assistantId),
            { id: assistantId, role: 'assistant', content }
          ]
        })
      }

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })

        // A network chunk can end mid-line, so keep the last piece
        const lines = buffer.split('\n')
        buffer = lines.pop()

        for (const line of lines) {
          if (!line) continue

          const event = JSON.parse(line)

          if (event.error) throw new Error(event.error)
          if (event.done) finished = true

          if (event.token) {
            answer += event.token
            showAnswer()
          }
        }
      }

      if (!finished) {
        throw new Error('The reply was cut off. Please try again.')
      }

    } catch (error) {
      undoSend(
        error.message || 'Something went wrong. Please try again.'
      )
    } finally {
      setIsLoading(false)
    }
  }

  // Enter to send
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="app">

      {/* Header */}
      <header className="header">

        <div className="brand">
          <div className="brand-icon">H</div>

          <div className="brand-info">
            <h2>HDFC</h2>
            <span>AI Banking Assistant</span>
          </div>
        </div>

        {user && (
          <div className="user-section">
            <div className="user-email">
              <span className="status-dot"></span>
              {user.email}
            </div>

            <button className="logout-btn" onClick={signOut}>
              <span>Logout</span>
            </button>
          </div>
        )}

      </header>

      {/* Main */}
      <main className="chat-container">

        {!user ? (

          <div className="login-screen">

            <div className="welcome-icon">H</div>

            <h1>Welcome to HDFC</h1>

            <p>
              Your intelligent banking assistant.
            </p>

            <button
              className="google-btn"
              onClick={signInWithGoogle}
            >
              Continue with Google
            </button>

            {apiError && (
              <p className="error">{apiError}</p>
            )}

          </div>

        ) : (

          <>

            {/* Messages */}
            <div className="messages-area">

              {messages.length === 0 && (

                <div className="empty-state">

                  <div className="welcome-icon">H</div>

                  <h1>How can I help you today?</h1>

                  <p>
                    Your banking, simplified.
                    Ask HDFC Assistant anything about your banking services.
                  </p>

                  <div className="suggestion-text">
                    Secure · Intelligent · Always here
                  </div>

                </div>

              )}

              {messages.map((msg, index) => (

                <div
                  key={index}
                  className={`message-row ${msg.role}`}
                >

                  {msg.role === 'assistant' && (
                    <div className="avatar">H</div>
                  )}

                  <div className="message-bubble">
                    {msg.role === 'assistant'
                      ? <ReactMarkdown remarkPlugins={[remarkGfm]}>
                          {msg.content.replace(/<br\s*\/?>/gi, ' ')}
                        </ReactMarkdown>
                      : msg.content}
                  </div>

                </div>

              ))}

              {isLoading && messages[messages.length - 1]?.role !== 'assistant' && (

                <div className="message-row assistant">

                  <div className="avatar">H</div>

                  <div className="message-bubble typing">
                    <span className="typing-dot"></span>
                    <span className="typing-dot"></span>
                    <span className="typing-dot"></span>
                    <span className="thinking-text">
                      HDFC Assistant is thinking...
                    </span>
                  </div>

                </div>

              )}

              <div ref={messagesEndRef} />

            </div>

            {/* Error */}
            {apiError && (
              <div className="error">
                {apiError}
              </div>
            )}

            {/* Input */}
            <div className="input-container">

              <div className="input-box">

                <textarea
                  ref={textareaRef}
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Message HDFC Assistant..."
                  rows={1}
                />

                <button
                  className="send-btn"
                  onClick={sendMessage}
                  disabled={isLoading || !message.trim()}
                  aria-label="Send message"
                >
                  ↑
                </button>

              </div>

              <p className="input-footer">
                Demo only, not an official HDFC Bank product. Verify important banking information.
              </p>

            </div>

          </>

        )}

      </main>

      {/* Styles */}
      <style>{`

        /* Global reset */
        * {
          box-sizing: border-box;
        }

        html,
        body,
        #root {
          width: 100%;
          height: 100%;
          margin: 0;
          padding: 0;
          border: none;
          background: #080b0a;
          overflow: hidden;
        }

        /* Override the default Vite styles */
        #root {
          max-width: none;
          display: block;
          text-align: left;
        }

        body {
          font-family: Inter, Arial, sans-serif;
          color: #f1f5f3;
        }

        button,
        textarea {
          font-family: inherit;
        }

        /* Main application */
        .app {
          width: 100%;
          height: 100dvh;
          display: flex;
          flex-direction: column;
          background:
            radial-gradient(
              ellipse at 50% 35%,
              rgba(20, 75, 55, 0.12),
              transparent 55%
            ),
            #080b0a;
          color: #f1f5f3;
          overflow: hidden;
        }

        /* Header */
        .header {
          width: 100%;
          min-height: 76px;
          padding: 0 5%;
          border-bottom: 1px solid rgba(255,255,255,0.07);
          display: flex;
          align-items: center;
          justify-content: space-between;
          background: rgba(10, 15, 13, 0.85);
          backdrop-filter: blur(15px);
        }

        .brand {
          display: flex;
          align-items: center;
          gap: 13px;
        }

        .brand-icon,
        .welcome-icon,
        .avatar {
          background: linear-gradient(135deg, #17634a, #103d30);
          color: white;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: 700;
        }

        .brand-icon {
          width: 43px;
          height: 43px;
          border-radius: 13px;
          font-size: 20px;
          box-shadow: 0 4px 18px rgba(23, 99, 74, 0.25);
        }

        .brand-info h2 {
          font-size: 19px;
          margin: 0;
          letter-spacing: -0.5px;
          color: #f5f7f6;
        }

        .brand-info span {
          font-size: 12px;
          color: #89958f;
          display: block;
          margin-top: 3px;
        }

        /* User section */
        .user-section {
          display: flex;
          align-items: center;
          gap: 20px;
        }

        .user-email {
          display: flex;
          align-items: center;
          gap: 9px;
          color: #aebbb4;
          font-size: 13px;
        }

        .status-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background: #36c58b;
          box-shadow: 0 0 10px rgba(54,197,139,0.6);
        }

        .logout-btn {
          padding: 9px 17px;
          border-radius: 9px;
          background: #151e1a;
          border: 1px solid #293a31;
          color: #cbd5ce;
          font-size: 13px;
          cursor: pointer;
          transition: 0.2s;
        }

        .logout-btn:hover {
          background: #20342a;
          border-color: #397457;
          color: white;
        }

        /* Chat container */
        .chat-container {
          flex: 1;
          min-height: 0;
          width: 100%;
          display: flex;
          flex-direction: column;
          padding: 0 5%;
        }

        /* Messages */
        .messages-area {
          flex: 1;
          min-height: 0;
          overflow-y: auto;
          padding: 35px 8px 35px 0;
          scrollbar-width: thin;
          scrollbar-color: #293a31 transparent;
        }

        .messages-area::-webkit-scrollbar {
          width: 6px;
        }

        .messages-area::-webkit-scrollbar-thumb {
          background: #293a31;
          border-radius: 10px;
        }

        /* Empty state */
        .empty-state {
          height: 100%;
          min-height: 350px;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          text-align: center;
          padding: 20px;
        }

        .welcome-icon {
          width: 68px;
          height: 68px;
          border-radius: 22px;
          font-size: 29px;
          margin-bottom: 24px;
          box-shadow: 0 0 45px rgba(23, 99, 74, 0.2);
        }

        .empty-state h1,
        .login-screen h1 {
          font-size: 27px;
          font-weight: 600;
          letter-spacing: -0.8px;
          color: #f0f5f2;
          margin: 0 0 12px;
        }

        .empty-state p,
        .login-screen p {
          color: #89958f;
          font-size: 14px;
          line-height: 1.7;
          max-width: 420px;
        }

        .suggestion-text {
          margin-top: 24px;
          color: #557866;
          font-size: 12px;
          letter-spacing: 1px;
        }

        /* Message rows */
        .message-row {
          display: flex;
          align-items: flex-start;
          gap: 13px;
          margin-bottom: 27px;
          animation: appear 0.25s ease;
        }

        @keyframes appear {
          from {
            opacity: 0;
            transform: translateY(8px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .message-row.user {
          justify-content: flex-end;
        }

        .message-row.assistant {
          justify-content: flex-start;
        }

        .avatar {
          min-width: 35px;
          height: 35px;
          border-radius: 12px;
          font-size: 14px;
        }

        .message-bubble {
          max-width: 78%;
          padding: 14px 18px;
          border-radius: 15px;
          font-size: 14px;
          line-height: 1.8;
          white-space: pre-wrap;
          overflow-wrap: anywhere;
        }

        .user .message-bubble {
          background: #174c3c;
          color: #f3f8f5;
          border: 1px solid #24664c;
          border-radius: 15px 15px 4px 15px;
        }

        .assistant .message-bubble {
          background: #121a16;
          border: 1px solid #24352b;
          color: #dce5df;
          border-radius: 4px 15px 15px 15px;
        }

        /* Markdown inside replies */
        .assistant .message-bubble {
          white-space: normal;
        }

        .message-bubble p,
        .message-bubble ul,
        .message-bubble ol {
          margin: 0 0 10px;
        }

        .message-bubble > :last-child {
          margin-bottom: 0;
        }

        /* Tables inside replies */
        .message-bubble table {
          display: block;
          overflow-x: auto;
          border-collapse: collapse;
          margin: 0 0 10px;
        }

        .message-bubble th,
        .message-bubble td {
          border: 1px solid #24352b;
          padding: 8px 10px;
          text-align: left;
          vertical-align: top;
        }

        /* Typing indicator */
        .typing {
          display: flex;
          align-items: center;
          gap: 5px;
          color: #8d9c92;
        }

        .typing-dot {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: #48a77b;
          animation: blink 1.2s infinite;
        }

        .typing-dot:nth-child(2) {
          animation-delay: 0.2s;
        }

        .typing-dot:nth-child(3) {
          animation-delay: 0.4s;
        }

        .thinking-text {
          margin-left: 7px;
          font-size: 13px;
        }

        @keyframes blink {
          0%, 80%, 100% {
            opacity: 0.3;
          }
          40% {
            opacity: 1;
          }
        }

        /* Input section */
        .input-container {
          padding: 15px 0 23px;
          width: 100%;
        }

        .input-box {
          display: flex;
          align-items: flex-end;
          gap: 12px;
          padding: 13px 14px 13px 19px;
          background: #111815;
          border: 1px solid #293a31;
          border-radius: 17px;
          box-shadow: 0 8px 30px rgba(0,0,0,0.2);
          transition: border 0.2s, box-shadow 0.2s;
        }

        .input-box:focus-within {
          border-color: #357456;
          box-shadow: 0 0 0 3px rgba(53,116,86,0.12);
        }

        .input-box textarea {
          flex: 1;
          min-width: 0;
          border: none;
          outline: none;
          resize: none;
          font-size: 15px;
          line-height: 1.6;
          max-height: 200px;
          background: transparent;
          color: #f1f5f3;
          caret-color: #45bd88;
        }

        .input-box textarea::placeholder {
          color: #77857d;
        }

        .send-btn {
          width: 39px;
          height: 39px;
          min-width: 39px;
          border: none;
          border-radius: 12px;
          background: #1b684b;
          color: white;
          font-size: 24px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: 0.2s;
        }

        .send-btn:hover:not(:disabled) {
          background: #25885f;
          transform: translateY(-2px);
        }

        .send-btn:disabled {
          background: #29342e;
          color: #78847c;
          cursor: not-allowed;
        }

        .input-footer {
          text-align: center;
          font-size: 11px;
          color: #68756d;
          margin-top: 14px;
        }

        /* Errors */
        .error {
          color: #ff7777;
          font-size: 13px;
          padding: 10px;
          text-align: center;
        }

        /* Login */
        .login-screen {
          flex: 1;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          text-align: center;
        }

        .google-btn {
          margin-top: 22px;
          padding: 14px 25px;
          background: #176044;
          color: white;
          border: 1px solid #267654;
          border-radius: 11px;
          font-size: 14px;
          font-weight: 500;
          cursor: pointer;
          transition: 0.2s;
        }

        .google-btn:hover {
          background: #207b56;
          transform: translateY(-2px);
        }

        /* Mobile responsive */
        @media (max-width: 600px) {

          .header {
            min-height: 68px;
            padding: 0 16px;
          }

          .brand-icon {
            width: 38px;
            height: 38px;
          }

          .user-email {
            display: none;
          }

          .chat-container {
            padding: 0 15px;
          }

          .message-bubble {
            max-width: 88%;
            font-size: 14px;
          }

          .empty-state h1 {
            font-size: 23px;
          }

          .input-container {
            padding-bottom: 15px;
          }

          .input-footer {
            font-size: 10px;
          }
        }

      `}</style>

    </div>
  )
}

export default App