#!/usr/bin/env python3
"""二进制消息打包库使用示例

包含一次请求消息和一次响应消息的打包与解包演示。
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binpack import Packer, Unpacker, UnpackError, Endian


def demo_request():
    print("=" * 60)
    print("【请求消息】用户登录请求")
    print("=" * 60)

    packer = Packer(endian=Endian.BIG)

    packer.write_uint16("msg_id", 1001)
    packer.write_uint32("sequence", 42)
    packer.write_int64("timestamp", 1717238400000)
    packer.write_string("username", "alice123")
    packer.write_string("password", "secret_password")
    packer.write_uint8("client_type", 2)
    packer.write_string("client_version", "2.1.0")

    data = packer.get_bytes()
    print(f"打包完成，总字节数: {len(data)}")
    print(f"字段数量: {packer.field_count()}")
    print(f"十六进制预览: {data[:32].hex()}..." if len(data) > 32 else f"十六进制: {data.hex()}")
    print()

    print("--- 解包请求消息 ---")
    unpacker = Unpacker(data, endian=Endian.BIG)

    msg_id = unpacker.read_uint16("msg_id")
    sequence = unpacker.read_uint32("sequence")
    timestamp = unpacker.read_int64("timestamp")
    username = unpacker.read_string("username")
    password = unpacker.read_string("password")
    client_type = unpacker.read_uint8("client_type")
    client_version = unpacker.read_string("client_version")

    print(f"消息ID (msg_id): {msg_id}")
    print(f"序列号 (sequence): {sequence}")
    print(f"时间戳 (timestamp): {timestamp}")
    print(f"用户名 (username): {username}")
    print(f"密码 (password): {password}")
    print(f"客户端类型 (client_type): {client_type}")
    print(f"客户端版本 (client_version): {client_version}")
    print(f"已读取字节: {unpacker.offset()} / {unpacker.size()}")
    print(f"是否还有剩余数据: {unpacker.has_more()}")
    print()

    return data


def demo_response(request_data):
    print("=" * 60)
    print("【响应消息】登录响应")
    print("=" * 60)

    packer = Packer(endian=Endian.BIG)

    packer.write_uint16("msg_id", 1001)
    packer.write_uint32("sequence", 42)
    packer.write_int32("status_code", 0)
    packer.write_string("status_msg", "OK")
    packer.write_int64("user_id", 88888)
    packer.write_string("nickname", "爱丽丝")
    packer.write_float64("balance", 12345.67)
    packer.write_uint8("vip_level", 5)
    packer.write_bytes("session_token", b"\xab\xcd\xef\x01\x23\x45\x67\x89" * 4)
    packer.write_uint16("friend_count", 128)

    data = packer.get_bytes()
    print(f"打包完成，总字节数: {len(data)}")
    print(f"字段数量: {packer.field_count()}")
    print()

    print("--- 解包响应消息 ---")
    unpacker = Unpacker(data, endian=Endian.BIG)

    msg_id = unpacker.read_uint16("msg_id")
    sequence = unpacker.read_uint32("sequence")
    status_code = unpacker.read_int32("status_code")
    status_msg = unpacker.read_string("status_msg")
    user_id = unpacker.read_int64("user_id")
    nickname = unpacker.read_string("nickname")
    balance = unpacker.read_float64("balance")
    vip_level = unpacker.read_uint8("vip_level")
    session_token = unpacker.read_bytes("session_token")
    friend_count = unpacker.read_uint16("friend_count")

    print(f"消息ID (msg_id): {msg_id}")
    print(f"序列号 (sequence): {sequence}")
    print(f"状态码 (status_code): {status_code}")
    print(f"状态消息 (status_msg): {status_msg}")
    print(f"用户ID (user_id): {user_id}")
    print(f"昵称 (nickname): {nickname}")
    print(f"余额 (balance): {balance:.2f}")
    print(f"VIP等级 (vip_level): {vip_level}")
    print(f"会话令牌 (session_token): {session_token.hex()}")
    print(f"好友数量 (friend_count): {friend_count}")
    print(f"已读取字节: {unpacker.offset()} / {unpacker.size()}")
    print(f"是否还有剩余数据: {unpacker.has_more()}")
    print()

    return data


def demo_error_handling():
    print("=" * 60)
    print("【错误演示】解包失败时的字段定位")
    print("=" * 60)

    print("--- 场景1: 数据不足，越界读取 ---")
    bad_data = b"\x00\x01\x00\x00\x00"
    unpacker = Unpacker(bad_data, endian=Endian.BIG)
    try:
        msg_id = unpacker.read_uint16("msg_id")
        print(f"msg_id 读取成功: {msg_id}")
        sequence = unpacker.read_uint32("sequence")
        print(f"sequence 读取成功: {sequence}")
    except UnpackError as e:
        print(f"解包错误: {e}")
        print(f"  - 出错字段: {e.field_name}")
        print(f"  - 字段类型: {e.field_type}")
        print(f"  - 偏移位置: {e.offset}")
    print()

    print("--- 场景2: 字符串长度异常 ---")
    packer = Packer(endian=Endian.BIG)
    packer.write_uint32("name.len", 99999)
    packer.write_bytes("name", b"short")
    data = packer.get_bytes()

    unpacker2 = Unpacker(data, endian=Endian.BIG)
    try:
        name = unpacker2.read_string("name")
        print(f"name 读取成功: {name}")
    except UnpackError as e:
        print(f"解包错误: {e}")
        print(f"  - 出错字段: {e.field_name}")
        print(f"  - 字段类型: {e.field_type}")
        print(f"  - 偏移位置: {e.offset}")
    print()

    print("--- 场景3: 小端模式测试 ---")
    packer_le = Packer(endian=Endian.LITTLE)
    packer_le.write_uint16("test_id", 0x1234)
    packer_le.write_int32("test_val", -1)
    data_le = packer_le.get_bytes()
    print(f"小端打包 0x1234 (uint16) + -1 (int32) = {data_le.hex()}")

    unpacker_le = Unpacker(data_le, endian=Endian.LITTLE)
    test_id = unpacker_le.read_uint16("test_id")
    test_val = unpacker_le.read_int32("test_val")
    print(f"小端解包: test_id={test_id:#06x}, test_val={test_val}")
    print()


def main():
    request_data = demo_request()
    response_data = demo_response(request_data)
    demo_error_handling()

    print("=" * 60)
    print("所有演示完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
