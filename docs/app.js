// Chatbot_url
// const CHATBOT_URL = "http://localhost:9000/chat";

let map;
let places; // 장소검색 객체
let currentMarker = null; // 클릭할 때만 갱신되는 마커
let currentInfoWindow = null; // 인포윈도우 전역변수 추가

// 고유 유저 ID 생성
const USER_ID_KEY = "ara_user_id";

let USER_ID = localStorage.getItem(USER_ID_KEY);
if (!USER_ID) {
    USER_ID = "user-" + crypto.randomUUID();
    localStorage.setItem(USER_ID_KEY, USER_ID);
}




// ------------------------------
// 2) 상세 정보 표시 + 카카오 장소검색 보완 + 길찾기 기능 (좌측 패널 버전)
// ------------------------------
function showFacilityDetail(facility) {
    const panel = document.getElementById("detail-panel");
    const list = document.getElementById("facility-list");
    const title = document.getElementById("sidebar-title");
    const nameEl = document.getElementById("detail-name");
    const addrEl = document.getElementById("detail-address");
    const typeEl = document.getElementById("detail-type");
    const extraEl = document.getElementById("detail-extra");
    const routeBtn = document.getElementById("btn-route");

    // 기본 정보 세팅
    nameEl.textContent = facility.name;
    addrEl.textContent = facility.address;
    typeEl.textContent = facility.type ?? "장애인 체육시설";
    extraEl.textContent = "카카오 정보 로딩중...";

    // 패널 전환: 목록 숨기고 상세 패널 보이기
    list.classList.add("hidden");
    panel.classList.remove("hidden");
    title.textContent = "시설 정보";

    // 길찾기 버튼 세팅
    routeBtn.classList.remove("hidden");
    routeBtn.onclick = () => openRoute(facility);

    // ★ 카카오 장소검색으로 전화번호 / 카테고리 / 상세보기 링크 보완
    places.keywordSearch(facility.name, function (result, status) {
        if (status === kakao.maps.services.Status.OK) {
            const place = result[0];
            const html =
                `전화번호: ${place.phone || "정보 없음"}<br>` +
                `카테고리: ${place.category_name}<br>` +
                `<a href="${place.place_url}" target="_blank" style="color:#1E90FF">카카오 상세정보 보기</a>`;

            extraEl.innerHTML = html;
        } else {
            extraEl.textContent = "추가 카카오 정보 없음";
        }
    });
}


// ------------------------------
// 4) 시설 클릭 시 지도 이동 + 마커 유지 1개만
// ------------------------------
function moveToFacility(lat, lng) {
    const newPos = new kakao.maps.LatLng(lat, lng);

    map.panTo(newPos);

    if (currentMarker !== null) {
        currentMarker.setMap(null);
    }

    currentMarker = new kakao.maps.Marker({
        map: map,
        position: newPos
    });
}


// ------------------------------
// 5) 내 현재 위치 GPS 처리
// ------------------------------
function getUserLocation() {
    if (!navigator.geolocation) {
        alert("GPS를 지원하지 않는 브라우저입니다.");
        return;
    }

    navigator.geolocation.getCurrentPosition(
        position => {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;

            const myPos = new kakao.maps.LatLng(lat, lng);

            // 현재 위치로 지도 이동
            map.panTo(myPos);

            // GPS 마커 표시
            new kakao.maps.Marker({
                map: map,
                position: myPos
            });
        },
        err => {
            console.log("GPS 불러오기 실패:", err);
        }
    );
}


// ------------------------------
// 6) 지도 초기화
// ------------------------------
function initMap() {
    const options = {
        center: new kakao.maps.LatLng(36.3504, 127.3845), // ★ 기본 중심: 대전
        level: 5
    };

    map = new kakao.maps.Map(document.getElementById("map"), options);

    places = new kakao.maps.services.Places(); // 장소검색 객체 생성

    getUserLocation();    // GPS 활성화
}


// 길찾기 열기 함수 추가
function openRoute(facility) {
    const url = `https://map.kakao.com/link/to/${facility.name},${facility.lat},${facility.lng}`;
    window.open(url, "_blank");
}

// 사용자 메시지 추가
function appendUserMessage(text) {
    const msgBox = document.getElementById("chat-messages");
    const el = document.createElement("div");
    el.className = "msg user";
    el.textContent = text;
    msgBox.appendChild(el);

    msgBox.scrollTop = msgBox.scrollHeight;
}

// 봇 메시지 추가
function appendBotMessage(text) {
    const msgBox = document.getElementById("chat-messages");
    const el = document.createElement("div");
    el.className = "msg bot";
    el.textContent = text;
    msgBox.appendChild(el);

    msgBox.scrollTop = msgBox.scrollHeight;
}

window.onload = function () {
    // if (!window.kakao || !kakao.maps) {
    //     alert("카카오맵 SDK 로드 실패. 새로고침 해주세요.");
    //     return;
    // }
    initMap();



    // 패널 DOM 요소들
    const chatPanel = document.getElementById("chat-panel");
    const listPanel = document.getElementById("facility-list");
    const detailPanel = document.getElementById("detail-panel");

    // 처음 화면은 챗봇 패널
    chatPanel.classList.remove("hidden");
    listPanel.classList.add("hidden");
    detailPanel.classList.add("hidden");

    // 기존 뒤로가기 버튼 로직 유지
    const backBtn = document.getElementById("btn-back");
    const title = document.getElementById("sidebar-title");
    const routeBtn = document.getElementById("btn-route");

    if (backBtn) {
        backBtn.onclick = () => {
            detailPanel.classList.add("hidden");
            listPanel.classList.remove("hidden");
            title.textContent = "추천 체육시설";
            routeBtn.classList.add("hidden");
        };
    }
};

// ------------------------------
// 챗봇 더미 응답 처리
// ------------------------------

// 사용자 메시지 전송 버튼 클릭
document.getElementById("chat-send-btn").onclick = () => {
    sendUserMessage();
};


// // 사용자 메시지 전송 처리
function sendUserMessage() {
    const input = document.getElementById("chat-input");
    const text = input.value.trim();
    if (!text) return;

    appendUserMessage(text);
    input.value = "";

    // 1) 챗봇 API 호출
    fetch("https://sport-backend.fly.dev/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            user_id: USER_ID,
            message: text,
            max_distance_km: null,
            current_address: null
        })
    })
        .then(res => res.json())
        .then(chat => {
            appendBotMessage(chat.reply);
            const payload = chat.backend_payload;
            if (!payload || !payload.sport || !payload.max_distance_km) {
                console.warn("추천조건 미완성 → /recommend 호출 안함");
                return;
            }
            // 2) 챗봇이 추천 요청을 했다면

            navigator.geolocation.getCurrentPosition(pos => {
                fetch("https://sport-backend.fly.dev/recommend", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        user_lat: pos.coords.latitude,
                        user_lng: pos.coords.longitude,
                        sport : payload.sport,
                        max_distance_km : payload.max_distance_km
                    })
                })
                    .then(res => res.json())
                    .then(list => {
                        //appendBotMessage("추천된 시설 목록을 보여드릴게요!");
                        showFacilityList(list);
                    });
            });
       });
}


function showFacilityList(facilities) {
    const listPanel = document.getElementById("facility-list");
    listPanel.innerHTML = "";

    facilities.forEach(f => {
        const li = document.createElement("li");
        li.className = "facility-item";
        li.textContent = `${f.name} (${f.distance_km}km)`;

        li.onclick = () => {
            moveToFacility(f.lat, f.lng);
            showFacilityDetail({
                name: f.name,
                address: f.address,
                type: f.sport,
                lat: f.lat,
                lng: f.lng
            });
        };

        listPanel.appendChild(li);
    });

    document.getElementById("chat-panel").classList.add("hidden");
    listPanel.classList.remove("hidden");
}


// 엔터 이벤트 (자동완성 충돌 없는 keyup 사용)
document.getElementById("chat-input").addEventListener("keyup", (e) => {
    if (e.key === "Enter") {
        sendUserMessage();
    }
});


function renderFacilitiesFromBackend(facilities) {
    const ul = document.getElementById("facility-list");
    ul.innerHTML = "";

    facilities.forEach(f => {
        const li = document.createElement("li");
        li.className = "facility-item";
        li.textContent = `${f.name} (${f.distance_km}km)`;

        li.onclick = () => {
            moveToFacility(f.lat, f.lng);
            showFacilityDetail({
                name: f.name,
                address: f.address,
                type: f.sport,
                lat: f.lat,
                lng: f.lng
            });
        };

        ul.appendChild(li);
    });
}