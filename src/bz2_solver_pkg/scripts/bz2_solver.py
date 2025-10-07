#!/usr/bin/env python3

import rospy
import bz2
from collections import Counter
from std_msgs.msg import String, Char

NODE_NAME   = "bz2_solver"
IN_TOPIC    = "/bz2_message"
OUT_TOPIC   = "/solution"

pub_solution = None

def on_bz2_message(msg: String):
    hex_str = (msg.data or "").strip()
    if not hex_str:
        rospy.logwarn("Boş hex mesajı.")
        return

    try:
        compressed_bytes = bytes.fromhex(hex_str)
    except ValueError as e:
        rospy.logwarn("Geçersiz hex: %s", str(e))
        return

    try:
        raw_bytes = bz2.decompress(compressed_bytes)
    except OSError as e:
        rospy.logwarn("BZip2 açma hatası: %s", str(e))
        return

    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        text = raw_bytes.decode("latin-1")

    if not text:
        rospy.logwarn("Açılmış metin boş.")
        return

    counts = Counter(text)
    max_freq = max(counts.values())
    most_common = sorted([ch for ch, c in counts.items() if c == max_freq])[0]

    ascii_code = ord(most_common)
    if not -128 <= ascii_code <= 127:
        ascii_code = ((ascii_code + 128) % 256) - 128

    out = Char()
    out.data = ascii_code
    pub_solution.publish(out)

    rospy.loginfo("Metin='%s' | En sık='%s' | ASCII=%d | freq=%d",
                  text, repr(most_common), out.data, max_freq)

def main():
    global pub_solution
    rospy.init_node(NODE_NAME, anonymous=True)
    pub_solution = rospy.Publisher(OUT_TOPIC, Char, queue_size=10)
    rospy.Subscriber(IN_TOPIC, String, on_bz2_message)
    rospy.loginfo("%s node çalışıyor. Dinlenen: %s  → Yayın: %s",
                  NODE_NAME, IN_TOPIC, OUT_TOPIC)
    rospy.spin()

if __name__ == "__main__":
    try:
        main()
    except rospy.ROSInterruptException:
        pass
