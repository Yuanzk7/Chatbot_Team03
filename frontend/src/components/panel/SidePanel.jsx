// 진로맵 패널: 상담 중에는 상담을 마치고 진로맵을 만드는 버튼만 둔다. 결과는 전체 화면(CareerMapScreen)에서 보여준다.
export default function SidePanel({ canSummarize, summarizing, summaryError, onSummarize, onClose }) {
  return (
    <aside id="career-map-panel" className="panel" aria-labelledby="career-map-title">
      <div className="panel-head">
        <h2 id="career-map-title">진로맵</h2>
        <button type="button" className="panel-close" onClick={onClose} aria-label="패널 닫기">
          ×
        </button>
      </div>
      <button type="button" className="summarize" onClick={onSummarize} disabled={!canSummarize}>
        {summarizing ? '정리하는 중…' : '상담 마치고 진로맵 만들기'}
      </button>
      {summaryError && <p className="panel-error">{summaryError}</p>}
      <p className="panel-empty">
        상담을 마칠 때 누르면 지금까지 나눈 이야기를 사용자 소개, 선택 기준, 후보 비교, 다음 탐색 행동으로 한 번에
        정리해요. 정리하면 상담이 끝나요.
      </p>
    </aside>
  )
}
