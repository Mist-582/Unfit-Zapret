local quic_v1 = string.char(0, 0, 0, 1)
local quic_v2_hdr = string.char(0xd0, 0x6b, 0x33, 0x43, 0xcf)
local quic_d29_hdr = string.char(0xd0, 0xff, 0x00, 0x00, 0x1d)

local function extract_quic_ids(payload)
    if not payload or #payload < 7 or payload:sub(2, 5) ~= quic_v1 then
        return nil
    end
    local dcid_len = payload:byte(6)
    local scid_pos = 7 + dcid_len
    if not dcid_len or dcid_len < 8 or dcid_len > 20 or #payload < scid_pos then
        return nil
    end
    local scid_len = payload:byte(scid_pos)
    if not scid_len or scid_len > 20 then
        return nil
    end
    local hdr_end = scid_pos + scid_len
    if #payload < hdr_end then
        return nil
    end
    return payload:sub(6, hdr_end)
end

function unfit_quic_phantom(ctx, desync)
    direction_cutoff_opposite(ctx, desync)
    if not desync.outgoing or not desync.dis.udp or not replay_first(desync) then
        return
    end
    local ids = extract_quic_ids(desync.dis.payload)
    if not ids then
        return
    end
    local hdr = quic_d29_hdr .. ids .. "\0\0"
    local pad_len = 1220 - #hdr
    if pad_len < 64 then
        pad_len = 64
    end
    rawsend_payload_segmented(desync, hdr .. string.rep("\0", pad_len))
end

function unfit_quic_double_upgrade(ctx, desync)
    direction_cutoff_opposite(ctx, desync)
    if not desync.outgoing or not desync.dis.udp or not replay_first(desync) then
        return
    end
    local ids = extract_quic_ids(desync.dis.payload)
    if not ids then
        return
    end
    local h_v2 = quic_v2_hdr .. ids
    rawsend_payload_segmented(desync, h_v2 .. string.rep("\0", math.max(64, 1200 - #h_v2)))
    local h_d29 = quic_d29_hdr .. ids
    rawsend_payload_segmented(desync, h_d29 .. string.rep("\0", math.max(64, 1220 - #h_d29)))
end
