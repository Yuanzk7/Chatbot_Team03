import yuni from '../assets/yuni.png'
import CareerMapView from '../components/panel/CareerMapView.jsx'
import { cardImage } from '../cardImages.js'

// 진로맵 결과 화면: 상담을 마치며 만든 진로맵을 전체 화면으로 보여준다. 정리하는 동안에는 기다림 화면을 보여준다.
export default function CareerMapScreen({ loading, displayName, card, careerMap, busy, onHome, onBack, onNewSession }) {
  if (loading) {
    return (
      <div className="app">
        <div className="map-loading" role="status">
          <img className="map-loading-avatar" src={yuni} alt="" />
          <p className="map-loading-title">윤이가 지금까지의 이야기를 정리하고 있어요</p>
          <p className="map-loading-sub">잠시만 기다려 주세요</p>
        </div>
      </div>
    )
  }

  const src = card ? cardImage(card.id) : null
  return (
    <div className="app">
      <header className="header">
        <button type="button" className="brand brand-link" onClick={onHome} title="첫 채팅 화면으로">
          <h1>CareerMate</h1>
          <p>나의 진로를 찾아가는 대화</p>
        </button>
      </header>

      <main className="map-screen">
        <div className="map-page">
          <section className="map-hero">
            <div className="map-hero-text">
              <img className="map-avatar" src={yuni} alt="" />
              <p className="map-eyebrow">상담을 마쳤어요</p>
              <h2>{displayName}님의 진로맵</h2>
              {/* 이전에 정리한 진로맵에는 소개가 없으므로 있을 때만 보여준다. */}
              {careerMap.profile && <p className="map-profile">{careerMap.profile}</p>}
              <p className="map-note">대화를 바탕으로 윤이가 정리한 내용이에요.</p>
            </div>
            {card && (
              <figure className="map-card">
                {src ? (
                  <img src={src} alt={`${card.name}: ${card.tagline}`} />
                ) : (
                  <span className="map-card-emoji" aria-hidden="true">
                    {card.emoji}
                  </span>
                )}
                <figcaption>
                  알아가기에서 받은 카드
                  <strong>{card.name}</strong>
                </figcaption>
              </figure>
            )}
          </section>

          <CareerMapView careerMap={careerMap} />

          <footer className="map-footer">
            <p className="map-updated">정리한 날: {new Date(careerMap.updated_at).toLocaleString('ko-KR')}</p>
            <div className="map-buttons">
              <button type="button" className="secondary" onClick={onBack}>
                대화 다시 보기
              </button>
              <button type="button" onClick={onNewSession} disabled={busy}>
                새 상담 시작하기
              </button>
            </div>
          </footer>
        </div>
      </main>
    </div>
  )
}
