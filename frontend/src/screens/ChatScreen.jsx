import MessageList from '../components/MessageList.jsx'
import Composer from '../components/Composer.jsx'
import SidePanel from '../components/panel/SidePanel.jsx'
import RoomList from '../components/RoomList.jsx'

// 상담 화면: 헤더 + (알아가기·진로 상담 목록 또는 고른 채팅의 말풍선 목록·입력창) + 사용자가 열었을 때의 진로맵 패널.
// nav가 없으면(나눌 수 없는 이전 버전 상담) 목록 없이 한 채팅만 보여준다.
export default function ChatScreen({ header, nav, chat, composer, panel }) {
  const showHome = nav?.view === 'home'
  return (
    <div className="app">
      <header className="header">
        <button type="button" className="brand brand-link" onClick={header.onHome} title="첫 채팅 화면으로">
          <h1>CareerMate</h1>
          <p>나의 진로를 찾아가는 대화</p>
        </button>
        <div className="header-right">
          <span className="user-name">
            {header.displayName}님
            {header.card && (
              <span className="user-card" title={header.card.meaning}>
                {header.card.emoji} {header.card.name}
              </span>
            )}
          </span>
          {/* 끝난 상담에서는 진로맵 결과 화면을 열고, 상담 중에는 진로맵을 만드는 패널을 연다. */}
          {panel.ended ? (
            <button type="button" className="secondary" onClick={panel.onShowMap}>
              진로맵
            </button>
          ) : (
            <button
              type="button"
              className={`secondary panel-toggle${panel.open ? ' open' : ''}`}
              onClick={panel.onToggle}
              aria-expanded={panel.open}
              aria-controls="career-map-panel"
            >
              진로맵
            </button>
          )}
          <button type="button" className="secondary" onClick={header.onNewSession} disabled={header.busy}>
            새 상담
          </button>
        </div>
      </header>

      <div className="layout">
        <main className="chat">
          {showHome ? (
            <RoomList rooms={nav.rooms} onOpen={nav.onOpen} />
          ) : (
            <>
              {nav && (
                <div className="chat-nav">
                  <button type="button" className="secondary back" onClick={nav.onBack}>
                    ← 목록
                  </button>
                  <strong>{nav.current.title}</strong>
                </div>
              )}
              <MessageList {...chat} />
              <Composer {...composer} />
            </>
          )}
        </main>
        {panel.open && !panel.ended && (
          <SidePanel
            canSummarize={panel.canSummarize}
            summarizing={panel.summarizing}
            summaryError={panel.summaryError}
            onSummarize={panel.onSummarize}
            onClose={panel.onClose}
          />
        )}
      </div>
    </div>
  )
}
