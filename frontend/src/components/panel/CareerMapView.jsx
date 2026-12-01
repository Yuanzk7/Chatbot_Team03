const STATUS_LABEL = { confirmed: '확인됨', unconfirmed: '미확인', withdrawn: '철회' }

// 진로맵 본문: 선택 기준·후보 비교·다음 탐색 행동 중 내용이 있는 항목만 보여준다.
// 빈 항목을 '아직 없어요'로 채우지 않아, 진로를 이미 정한 사용자의 결과도 빈칸 위주로 보이지 않게 한다.
export default function CareerMapView({ careerMap }) {
  const { criteria, candidates, next_actions: actions } = careerMap
  const selected = actions.filter((a) => a.selected)
  const proposed = actions.filter((a) => !a.selected)
  const sections = []

  if (criteria.length > 0) {
    sections.push({
      key: 'criteria',
      title: '선택 기준',
      body: (
        <ul className="map-chips">
          {criteria.map((c) => (
            <li key={c.id} className={`map-chip ${c.status}`}>
              <span className={`badge ${c.status}`}>{STATUS_LABEL[c.status]}</span>
              {c.text}
            </li>
          ))}
        </ul>
      ),
    })
  }

  if (candidates.length > 0) {
    sections.push({
      key: 'candidates',
      title: '후보 비교',
      body:
        criteria.length > 0 ? (
          <div className="map-table-wrap">
            <table className="map-table">
              <thead>
                <tr>
                  <th scope="col">기준</th>
                  {candidates.map((cand) => (
                    <th scope="col" key={cand.name}>
                      {cand.name}
                      <span className={`badge source ${cand.source}`}>
                        {cand.source === 'user' ? '내가 언급' : '챗봇 소개'}
                      </span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {criteria.map((c) => (
                  <tr key={c.id}>
                    <th scope="row">{c.text}</th>
                    {candidates.map((cand) => {
                      // 모델이 근거 없이 설명을 지어내지 않도록, 빠진 기준은 빈칸 대신 '추가 확인 필요'로 보여준다
                      const found = cand.by_criteria.find((n) => n.criterion_id === c.id)
                      return (
                        <td key={cand.name}>
                          {found ? found.note : <span className="needs-check">추가 확인 필요</span>}
                        </td>
                      )
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <ul className="map-chips">
            {candidates.map((cand) => (
              <li key={cand.name} className="map-chip">
                {cand.name}
                <span className={`badge source ${cand.source}`}>
                  {cand.source === 'user' ? '내가 언급' : '챗봇 소개'}
                </span>
              </li>
            ))}
          </ul>
        ),
    })
  }

  // 대화에서 직접 해보기로 한 일이 있을 때만 보여준다.
  if (selected.length > 0) {
    sections.push({
      key: 'selected',
      title: '내가 해보기로 한 일',
      body: (
        <ul className="map-actions-list selected">
          {selected.map((a) => (
            <li key={a.text}>{a.text}</li>
          ))}
        </ul>
      ),
    })
  }

  if (proposed.length > 0) {
    sections.push({
      key: 'proposed',
      title: '제안된 행동',
      body: (
        <ul className="map-actions-list">
          {proposed.map((a) => (
            <li key={a.text}>{a.text}</li>
          ))}
        </ul>
      ),
    })
  }

  return sections.map((s, i) => (
    <section key={s.key} className="map-section" style={{ animationDelay: `${(i + 1) * 120}ms` }}>
      <h3>{s.title}</h3>
      {s.body}
    </section>
  ))
}
