// 라포 카드 그림 파일(assets/cards/card-<id>.webp)을 찾는다. 없으면 null을 돌려 이모지 카드로 대신한다.
const images = import.meta.glob('./assets/cards/card-*.webp', { eager: true, import: 'default' })

export function cardImage(id) {
  return images[`./assets/cards/card-${id}.webp`] ?? null
}
