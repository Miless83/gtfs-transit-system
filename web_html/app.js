// College Transit Intelligence & Campus Safety — Pure JavaScript Client

// Stop Data along Uttara Kannada NH-66 Corridor
const BUS_STOPS = {
    "STP_GOK_01": { name: "Gokarna Bus Stand", lat: 14.5432, lon: 74.3188 },
    "STP_MAD_01": { name: "Madangeri Junction (NH-66)", lat: 14.5120, lon: 74.3820 },
    "STP_KUM_01": { name: "Kumta Old Bus Stand", lat: 14.4285, lon: 74.4187 },
    "STP_HON_01": { name: "Honnavar Bus Stand", lat: 14.2812, lon: 74.4485 },
    "STP_BHA_01": { name: "Bhatkal Circle", lat: 13.9782, lon: 74.5512 }
};

// High-resolution Highway Coordinates strictly following NH-66 coastal curves
const NH66_WAYPOINTS = [
    [14.5432, 74.3188], [14.5410, 74.3240], [14.5385, 74.3280], [14.5320, 74.3410],
    [14.5240, 74.3580], [14.5180, 74.3720], [14.5120, 74.3820], [14.4980, 74.3910],
    [14.4750, 74.4020], [14.4520, 74.4110], [14.4285, 74.4187], [14.3950, 74.4260],
    [14.3520, 74.4350], [14.3150, 74.4420], [14.2812, 74.4485], [14.2400, 74.4600],
    [14.1950, 74.4780], [14.1500, 74.4950], [14.1050, 74.5120], [14.0500, 74.5290],
    [14.0150, 74.5410], [13.9782, 74.5512]
];

// Alternate Coastal Bypass & Railway
const COASTAL_ALT = [
    [14.5432, 74.3188], [14.5280, 74.3290], [14.5050, 74.3410], [14.4720, 74.3650], [14.4285, 74.4187]
];
const KONKAN_RAIL = [
    [14.5380, 74.3520], [14.4310, 74.4250], [14.2750, 74.4510], [13.9850, 74.5580]
];

// 12 Active Fleet Buses
const FLEET_BUSES = [
    { id: "KA-47-F-1204", route: "Kumta ➔ Gokarna", lat: 14.5280, lon: 74.3510, speed: 41.2, delay: 4, status: "On-Time" },
    { id: "KA-47-F-0982", route: "Kumta ➔ Honnavar", lat: 14.3520, lon: 74.4350, speed: 38.5, delay: 6, status: "Moderate Delay" },
    { id: "KA-47-F-1550", route: "Kumta ➔ Karwar Express", lat: 14.5120, lon: 74.3820, speed: 44.0, delay: 2, status: "On-Time" },
    { id: "KA-47-F-0811", route: "Kumta ➔ Siddapura Ghat", lat: 14.4410, lon: 74.4350, speed: 32.0, delay: 8, status: "Moderate Delay" },
    { id: "KA-47-F-1340", route: "Gokarna ➔ Ankola Local", lat: 14.5610, lon: 74.3120, speed: 36.5, delay: 3, status: "On-Time" },
    { id: "KA-47-F-1622", route: "Honnavar ➔ Bhatkal Shuttle", lat: 14.1500, lon: 74.4950, speed: 46.0, delay: 5, status: "On-Time" }
];

const STUDENTS = [
    { name: "Rahul Nayak", id: "1AY22CS089", dept: "CSE", bus: "KA-47-F-1204", status: "BOARDED", loc: "Near Madangeri" },
    { name: "Pooja Hegde", id: "1AY22IS045", dept: "ISE", bus: "KA-47-F-0982", status: "BOARDED", loc: "Near Manki" },
    { name: "Vinayak Bhat", id: "1AY22EC034", dept: "ECE", bus: "KA-47-F-1550", status: "WAITING", loc: "Gokarna Stand" },
    { name: "Sneha Pai", id: "1AY22CS112", dept: "CSE", bus: "KA-47-F-1204", status: "BOARDED", loc: "Near Mirjan" },
    { name: "Aditya Prabhu", id: "1AY22ME012", dept: "MECH", bus: "Arrived", status: "REACHED", loc: "Campus Gate" }
];

let studentMap, teacherMap;
let studentBusMarker;
let teacherMarkers = [];

// Initialize Page
window.addEventListener("DOMContentLoaded", () => {
    initClock();
    initStudentMap();
    initTeacherMap();
    updateTripPlan();
    renderFleetTable();
    renderStudentRoster();

    // Auto-update every 5 seconds
    setInterval(() => {
        updateRealtimeTelemetry();
    }, 5000);
});

// Real-Time Clock
function initClock() {
    function tick() {
        const now = new Date();
        document.getElementById("liveClockDisplay").textContent = now.toLocaleTimeString();
    }
    tick();
    setInterval(tick, 1000);
}

// Switch Role Portals
function switchRole(role) {
    document.getElementById("btnStudentRole").classList.toggle("active", role === 'STUDENT');
    document.getElementById("btnTeacherRole").classList.toggle("active", role === 'TEACHER');
    document.getElementById("studentPortal").classList.toggle("active", role === 'STUDENT');
    document.getElementById("teacherPortal").classList.toggle("active", role === 'TEACHER');

    setTimeout(() => {
        if (role === 'STUDENT' && studentMap) studentMap.invalidateSize();
        if (role === 'TEACHER' && teacherMap) teacherMap.invalidateSize();
    }, 200);
}

// Student Commute Status Button Handler
function setCommuteState(state) {
    const btns = document.querySelectorAll('.action-grid .status-btn');
    btns.forEach(b => b.classList.remove('active'));
    event.target.classList.add('active');

    const now = new Date();
    const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });

    // Update logged student in roster
    STUDENTS[0].status = state;
    STUDENTS[0].time = timeStr;
    if (state === 'REACHED') {
        STUDENTS[0].loc = "College Campus Gate";
        STUDENTS[0].bus = "Arrived";
    } else if (state === 'WAITING') {
        STUDENTS[0].loc = "Gokarna Stand";
        STUDENTS[0].bus = "Next Bus";
    }

    const feedback = document.getElementById("commuteFeedback");
    if (state === 'WAITING') {
        feedback.innerHTML = `📍 Status logged at <b>${timeStr}</b>: <b>Waiting at Gokarna Bus Stand</b>. Teachers notified.`;
    } else if (state === 'BOARDED') {
        feedback.innerHTML = `🚌 Status logged at <b>${timeStr}</b>: <b>Onboard Bus KA-47-F-1204</b>. GPS streaming active.`;
    } else if (state === 'REACHED') {
        feedback.innerHTML = `🏫 Status logged at <b>${timeStr}</b>: <b>Safely Reached College Campus</b>. Attendance logged!`;
    } else if (state === 'STUCK') {
        feedback.innerHTML = `🚨 Status logged at <b>${timeStr}</b>: <b>Bus Tyre Puncture / Incident</b> logged. Teachers notified!`;
    }

    renderStudentRoster();
    updateTeacherRadarPins();
}

// Initialize Student Google Maps View
function initStudentMap() {
    studentMap = L.map('studentMap').setView([14.5120, 74.3820], 11);

    // Google Maps Roadmap layer
    L.tileLayer('https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}', {
        maxZoom: 19,
        attribution: 'Map data &copy; Google Maps'
    }).addTo(studentMap);

    // Primary NH-66 highway line
    L.polyline(NH66_WAYPOINTS, {
        color: '#2563EB',
        weight: 6,
        opacity: 0.9
    }).addTo(studentMap);

    // Coastal Alternate Road
    L.polyline(COASTAL_ALT, {
        color: '#10B981',
        weight: 4,
        dashArray: '6, 8',
        opacity: 0.8
    }).addTo(studentMap);

    // Konkan Railway Line
    L.polyline(KONKAN_RAIL, {
        color: '#F59E0B',
        weight: 4,
        dashArray: '4, 6',
        opacity: 0.8
    }).addTo(studentMap);

    // Stops markers
    for (const [id, s] of Object.entries(BUS_STOPS)) {
        L.circleMarker([s.lat, s.lon], {
            radius: 6,
            color: '#1E3A8A',
            fillColor: '#FFFFFF',
            fillOpacity: 1,
            weight: 2
        }).bindPopup(`<b>📍 ${s.name}</b>`).addTo(studentMap);
    }

    // Dynamic Bus Marker
    studentBusMarker = L.marker([14.5385, 74.3280], {
        icon: L.divIcon({
            html: '<div style="font-size:24px; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));">🚌</div>',
            iconSize: [28, 28],
            className: 'bus-pin'
        })
    }).bindPopup("<b>🚌 Bus KA-47-F-1204</b><br>Approaching your stop").addTo(studentMap);
}

// Initialize Teacher Google Maps Radar
function initTeacherMap() {
    teacherMap = L.map('teacherMap').setView([14.4285, 74.4187], 10);

    L.tileLayer('https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}', {
        maxZoom: 19,
        attribution: 'Map data &copy; Google Maps'
    }).addTo(teacherMap);

    L.polyline(NH66_WAYPOINTS, { color: '#2563EB', weight: 5, opacity: 0.85 }).addTo(teacherMap);
    L.polyline(COASTAL_ALT, { color: '#10B981', weight: 3, dashArray: '6, 6' }).addTo(teacherMap);
    L.polyline(KONKAN_RAIL, { color: '#F59E0B', weight: 3, dashArray: '4, 4' }).addTo(teacherMap);

    updateTeacherRadarPins();
}

// Update Teacher Radar Pins
function updateTeacherRadarPins() {
    teacherMarkers.forEach(m => teacherMap.removeLayer(m));
    teacherMarkers = [];

    // Live buses
    FLEET_BUSES.forEach(b => {
        const m = L.marker([b.lat, b.lon], {
            icon: L.divIcon({
                html: '<div style="font-size:22px;">🚌</div>',
                iconSize: [24, 24]
            })
        }).bindPopup(`<b>🚌 ${b.id}</b><br>${b.route}<br>Speed: ${b.speed} km/h &bull; Delay: +${b.delay}m`);
        m.addTo(teacherMap);
        teacherMarkers.push(m);
    });

    // Students
    STUDENTS.forEach(s => {
        const m = L.marker([14.5240 + Math.random()*0.02, 74.3580 + Math.random()*0.02], {
            icon: L.divIcon({
                html: '<div style="font-size:18px;">📍</div>',
                iconSize: [20, 20]
            })
        }).bindPopup(`<b>🎓 ${s.name}</b> (${s.id})<br>Status: ${s.status}<br>Bus: ${s.bus}`);
        m.addTo(teacherMap);
        teacherMarkers.push(m);
    });
}

// Dynamic Commute Trip Planner
function updateTripPlan() {
    const origKey = document.getElementById("originSelect").value;
    const destKey = document.getElementById("destSelect").value;

    const orig = BUS_STOPS[origKey];
    const dest = BUS_STOPS[destKey];

    // Compute simple ETA & countdown based on real time
    const now = new Date();
    const waitMins = 11;
    const arrivalTime = new Date(now.getTime() + waitMins * 60000);

    document.getElementById("busArrivalClock").textContent = arrivalTime.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    document.getElementById("busCountdownMins").textContent = `~${waitMins} mins`;
    document.getElementById("busDistanceAway").textContent = "6.8 km away";
    document.getElementById("busNumberPlate").textContent = "KA-47-F-1204";

    // Alternate upcoming buses
    const upcomingContainer = document.getElementById("upcomingBusesList");
    const next1 = new Date(now.getTime() + 25 * 60000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const next2 = new Date(now.getTime() + 40 * 60000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    upcomingContainer.innerHTML = `
        <div class="upcoming-bus-item">
            <span>NWKRTC Express Bus</span>
            <b>${next1} (in ~25m)</b>
        </div>
        <div class="upcoming-bus-item">
            <span>Bhatkal Ordinary Shuttle</span>
            <b>${next2} (in ~40m)</b>
        </div>
    `;
}

// Periodic Telemetry Update (Simulates live movement)
function updateRealtimeTelemetry() {
    const now = new Date();
    const sec = now.getSeconds();

    // Slightly move approaching bus along NH-66
    const ptIdx = Math.floor((sec / 60) * 8);
    const pt = NH66_WAYPOINTS[ptIdx % NH66_WAYPOINTS.length];

    if (studentBusMarker) {
        studentBusMarker.setLatLng([pt[0], pt[1]]);
    }

    const dist = (4.5 + Math.sin(sec) * 1.5).toFixed(1);
    const spd = (36.0 + Math.cos(sec) * 3.0).toFixed(1);

    const distEl = document.getElementById("busDistanceAway");
    if (distEl) distEl.textContent = `${dist} km away`;

    const spdEl = document.getElementById("busSpeed");
    if (spdEl) spdEl.textContent = `${spd} km/h`;

    const coordEl = document.getElementById("busGpsCoord");
    if (coordEl) coordEl.textContent = `${pt[0].toFixed(4)}°N, ${pt[1].toFixed(4)}°E`;
}

// Render Fleet Table
function renderFleetTable() {
    const tbody = document.querySelector("#fleetTable tbody");
    if (!tbody) return;
    tbody.innerHTML = FLEET_BUSES.map(b => `
        <tr>
            <td><b>${b.id}</b></td>
            <td>${b.route}</td>
            <td>${b.speed} km/h</td>
            <td>+${b.delay}m</td>
            <td><span class="badge-boarded">${b.status}</span></td>
        </tr>
    `).join("");
}

// Render Student Roster
function renderStudentRoster() {
    const list = document.getElementById("studentRosterList");
    if (!list) return;
    list.innerHTML = STUDENTS.map(s => `
        <div class="roster-item" style="border-left: 3px solid ${s.status === 'REACHED' ? '#16A34A' : (s.status === 'WAITING' ? '#8B5CF6' : '#3B82F6')};">
            <div>
                <strong>${s.name}</strong> (${s.id})
                <div style="font-size:11px; color:#64748B;">${s.dept} &bull; ${s.bus} &bull; ${s.loc}</div>
                <div style="font-size:11px; font-weight:600; color:#1E3A8A; margin-top:2px;">⏱️ Logged: ${s.time || '11:15 AM'}</div>
            </div>
            <span class="${s.status === 'REACHED' ? 'badge-reached' : 'badge-boarded'}">${s.status}</span>
        </div>
    `).join("");
}
