document.addEventListener('DOMContentLoaded', () => {
    const taskItems = document.querySelectorAll('.task-list li');
    const colorPalette = document.getElementById('color-palette');
    const colorOptions = document.querySelectorAll('.color-option');
    let currentCircle = null;
    let currentTaskId = null;

    // 각 청소 항목의 동그라미에 클릭 이벤트 추가
    taskItems.forEach(item => {
        const circle = item.querySelector('.status-circle');
        if (circle && !circle.classList.contains('readonly')) {
            circle.addEventListener('click', (e) => {
                e.stopPropagation(); // 이벤트 버블링 방지
                currentCircle = e.target;
                currentTaskId = item.dataset.taskId;
                
                // 팔레트 위치 설정 및 표시
                const circleRect = currentCircle.getBoundingClientRect();
                colorPalette.style.display = 'flex';
                colorPalette.style.top = `${window.scrollY + circleRect.top - 50}px`;
                colorPalette.style.left = `${window.scrollX + circleRect.left - (colorPalette.offsetWidth / 2) + (circleRect.width / 2)}px`;
            });
        }
    });

    // 색상 팔레트에서 색상 선택 시
    colorOptions.forEach(option => {
        option.addEventListener('click', (e) => {
            const selectedColor = e.target.dataset.color;
            
            if (currentTaskId && currentCircle) {
                // 서버에 상태 업데이트 요청
                fetch(`/api/task/update/${currentTaskId}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ status: selectedColor }),
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // 화면의 동그라미 색상 즉시 변경
                        currentCircle.className = `status-circle ${data.new_status}`;
                    }
                })
                .catch(error => console.error('Error:', error));
            }
            colorPalette.style.display = 'none';
        });
    });

    // 페이지의 다른 곳을 클릭하면 팔레트 숨기기
    document.addEventListener('click', (e) => {
        if (!colorPalette.contains(e.target)) {
            colorPalette.style.display = 'none';
        }
    });
});
