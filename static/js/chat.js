function setupSocket(username, room) {
    const socket = io();
    const chatBox = document.getElementById('chat-box');

    // Correct join event
    socket.emit('join', { 'username': username, 'room': room });

    // Listen for incoming messages
    socket.on('message', function(data) {
        const messageElem = document.createElement('p');
        messageElem.innerHTML = `<strong>${data.username}:</strong> ${data.msg}`;
        chatBox.appendChild(messageElem);
        chatBox.scrollTop = chatBox.scrollHeight;
    });

    // Send message when button clicked
    document.getElementById('send-btn').onclick = () => {
        const msgInput = document.getElementById('message');
        const msg = msgInput.value.trim();
        if (msg !== "") {
            socket.emit('send_message', { 'username': username, 'room': room, 'msg': msg });
            msgInput.value = '';
        }
    };
}
