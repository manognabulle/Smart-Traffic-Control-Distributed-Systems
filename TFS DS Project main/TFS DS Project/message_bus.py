import queue
import threading

class MessageBus:
    def __init__(self, num_signals):
        self.queues = {i: queue.Queue() for i in range(num_signals)}
        self.message_count = 0
        self.lock = threading.Lock()
        
    def broadcast(self, sender_id, message):
        """Send a message to all signals except the sender."""
        with self.lock:
            for i in self.queues:
                if i != sender_id:
                    self.queues[i].put(message)
                    self.message_count += 1

    def receive_messages(self, signal_id):
        """Retrieve all pending messages for a given signal."""
        messages = []
        q = self.queues[signal_id]
        while not q.empty():
            try:
                messages.append(q.get_nowait())
            except queue.Empty:
                break
        return messages

    def get_and_reset_message_count(self):
        with self.lock:
            count = self.message_count
            self.message_count = 0
            return count

