
import { useEffect, useRef, useState } from 'react'
import { supabase } from './lib/supabase'

function App() {
  const [message, setMessage] = useState('')
  const [user, setUser] = useState(null)
  const [messages, setMessages] = useState([])
  const [apiError, setApiError] = useState(null)
  const [isLoading, setIsLoading] = useState(false)

  const messagesEndRef = useRef(null)

  // Authentication session
  useEffect(() => {
    const getSession = async () => {
      const { data: { session } } =
        await supabase.auth.getSession()

      setUser(session?.user ?? null)
    }

    getSession()

    const { data: { subscription } } =
      supabase.auth.onAuthStateChange(
        (event, session) => {
          setUser(session?.user ?? null)
        }
      )

    return () => subscription.unsubscribe()
  }, [])

  // Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: 'smooth'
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

  // Send message to Nivara
  const sendMessage = async () => {
    const userMessage = message.trim()

    if (!userMessage || isLoading) return

    setApiError(null)
    setIsLoading(true)

    try {
      const { data: { session } } =
        await supabase.auth.getSession()

      if (!session) {
        setApiError('Please login first.')
        return
      }

      const response = await fetch(
        'http://127.0.0.1:8000/chat',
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
        setApiError('Session expired. Please login again.')
        return
      }

      if (!response.ok) {
        const errorData = await response.json()

        throw new Error(
          errorData.detail || `HTTP Error: ${response.status}`
        )
      }

      const data = await response.json()

      // Add both messages to the frontend conversation
      setMessages(prev => [
        ...prev,
        { role: 'user', content: userMessage },
        { role: 'assistant', content: data.response }
      ])

      setMessage('')

    } catch (error) {
      setApiError(
        error.message || 'Something went wrong. Please try again.'
      )
    } finally {
      setIsLoading(false)
    }
  }

  // Handle Enter key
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
          <div className="brand-icon">N</div>
          <div>
            <h2>Nivara</h2>
            <span>AI Banking Assistant</span>
          </div>
        </div>

        {user && (
          <div className="user-section">
            <span>{user.email}</span>
            <button className="logout-btn" onClick={signOut}>
              Logout
            </button>
          </div>
        )}
      </header>

      {/* Main Chat */}
      <main className="chat-container">

        {!user ? (
          <div className="login-screen">
            <div className="welcome-icon">N</div>
            <h1>Welcome to Nivara</h1>
            <p>Your intelligent banking assistant.</p>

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
            <div className="messages-area">

              {messages.length === 0 && (
                <div className="empty-state">
                  <div className="welcome-icon">N</div>
                  <h1>How can I help you today?</h1>
                  <p>
                    Ask me anything about your banking services.
                  </p>
                </div>
              )}

              {messages.map((msg, index) => (
                <div
                  key={index}
                  className={`message-row ${msg.role}`}
                >
                  {msg.role === 'assistant' && (
                    <div className="avatar">N</div>
                  )}

                  <div className="message-bubble">
                    {msg.content}
                  </div>
                </div>
              ))}

              {isLoading && (
                <div className="message-row assistant">
                  <div className="avatar">N</div>
                  <div className="message-bubble typing">
                    Nivara is thinking...
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />

            </div>

            {apiError && (
              <div className="error">
                {apiError}
              </div>
            )}

            {/* Message Input */}
            <div className="input-container">
              <div className="input-box">
                <textarea
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Message Nivara..."
                  rows={1}
                  disabled={isLoading}
                />

                <button
                  className="send-btn"
                  onClick={sendMessage}
                  disabled={isLoading || !message.trim()}
                >
                  ↑
                </button>
              </div>

              <p className="input-footer">
                Nivara can make mistakes. Verify important banking information.
              </p>
            </div>
          </>
        )}

      </main>

      {/* Styling */}
      <style>{`
        * {
          box-sizing: border-box;
        }

        body {
          margin: 0;
          font-family: Inter, Arial, sans-serif;
          background: #ffffff;
          color: #202123;
        }

        .app {
          height: 100vh;
          display: flex;
          flex-direction: column;
        }

        .header {
          height: 70px;
          padding: 0 28px;
          border-bottom: 1px solid #e5e7eb;
          display: flex;
          align-items: center;
          justify-content: space-between;
        }

        .brand {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .brand-icon,
        .welcome-icon,
        .avatar {
          background: #174c3c;
          color: white;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: bold;
        }

        .brand-icon {
          width: 38px;
          height: 38px;
          border-radius: 12px;
        }

        .brand h2 {
          font-size: 18px;
          margin: 0;
        }

        .brand span {
          font-size: 12px;
          color: #777;
        }

        .user-section {
          display: flex;
          align-items: center;
          gap: 18px;
          font-size: 13px;
          color: #666;
        }

        .logout-btn {
          background: white;
          border: 1px solid #ddd;
          padding: 8px 14px;
          border-radius: 8px;
          cursor: pointer;
        }

        .chat-container {
          flex: 1;
          min-height: 0;
          display: flex;
          flex-direction: column;
          max-width: 900px;
          width: 100%;
          margin: auto;
          padding: 0 24px;
        }

        .messages-area {
          flex: 1;
          min-height: 0;
          overflow-y: auto;
          padding: 30px 0;
        }

        .empty-state {
          height: 100%;
          min-height: 300px;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          text-align: center;
        }

        .welcome-icon {
          width: 55px;
          height: 55px;
          border-radius: 18px;
          font-size: 24px;
          margin-bottom: 16px;
        }

        .empty-state h1,
        .login-screen h1 {
          font-size: 25px;
          font-weight: 600;
        }

        .empty-state p,
        .login-screen p {
          color: #777;
          font-size: 14px;
        }

        .message-row {
          display: flex;
          align-items: flex-start;
          gap: 12px;
          margin-bottom: 26px;
        }

        .message-row.user {
          justify-content: flex-end;
        }

        .message-row.assistant {
          justify-content: flex-start;
        }

        .avatar {
          min-width: 32px;
          height: 32px;
          border-radius: 11px;
        }

        .message-bubble {
          max-width: 75%;
          padding: 13px 17px;
          border-radius: 16px;
          font-size: 15px;
          line-height: 1.7;
          white-space: pre-wrap;
          overflow-wrap: anywhere;
        }

        .user .message-bubble {
          background: #f0f0f0;
          border-radius: 16px 16px 3px 16px;
        }

        .assistant .message-bubble {
          background: #ffffff;
          border: 1px solid #eeeeee;
          border-radius: 3px 16px 16px 16px;
        }

        .typing {
          color: #888;
          font-style: italic;
        }

        .input-container {
          padding: 15px 0 20px;
        }

        .input-box {
          display: flex;
          align-items: flex-end;
          gap: 10px;
          padding: 12px 14px;
          border: 1px solid #ddd;
          border-radius: 18px;
          box-shadow: 0 2px 8px rgba(0,0,0,0.04);
        }

        .input-box textarea {
          flex: 1;
          border: none;
          outline: none;
          resize: none;
          font-family: inherit;
          font-size: 15px;
          line-height: 1.5;
          max-height: 150px;
          background: transparent;
          color: #000000;
        }

        .send-btn {
          width: 36px;
          height: 36px;
          border: none;
          border-radius: 50%;
          background: #174c3c;
          color: white;
          font-size: 23px;
          cursor: pointer;
        }

        .send-btn:disabled {
          background: #aaa;
          cursor: not-allowed;
        }

        .input-footer {
          text-align: center;
          font-size: 11px;
          color: #999;
          margin-top: 12px;
        }

        .error {
          color: #dc2626;
          font-size: 13px;
          padding: 10px;
          text-align: center;
        }

        .login-screen {
          flex: 1;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
        }

        .google-btn {
          margin-top: 20px;
          padding: 13px 24px;
          background: #174c3c;
          color: white;
          border: none;
          border-radius: 10px;
          font-size: 14px;
          cursor: pointer;
        }

        @media (max-width: 600px) {
          .header {
            padding: 0 15px;
          }

          .user-section span {
            display: none;
          }

          .chat-container {
            padding: 0 14px;
          }

          .message-bubble {
            max-width: 88%;
          }

          .empty-state h1 {
            font-size: 21px;
          }
        }
      `}</style>

    </div>
  )
}

export default App
