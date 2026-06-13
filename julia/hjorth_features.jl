#!/usr/bin/env julia

# Minimal Julia Hjorth feature prototype.
#
# This script intentionally uses only Julia standard-library functionality so
# it can serve as a low-friction parity target before adding heavier GSP
# packages. Input is a numeric CSV matrix with channels as rows and samples as
# columns. Output is a numeric CSV matrix with one row per retained window and
# flattened (channel, Hjorth) features in the Python-compatible order:
# ch1_activity, ch1_mobility, ch1_complexity, ch2_activity, ...

using DelimitedFiles
using Statistics

struct HjorthConfig
    fs::Int
    window_samples::Int
    step_samples::Int
    derivative_scale_by_fs::Bool
    eps::Float64
end

function parse_args(args::Vector{String})::Dict{String,String}
    parsed = Dict{String,String}()
    i = 1
    while i <= length(args)
        key = args[i]
        if !startswith(key, "--")
            error("Unexpected positional argument: $(key)")
        end
        if i == length(args) || startswith(args[i + 1], "--")
            parsed[key[3:end]] = "true"
            i += 1
        else
            parsed[key[3:end]] = args[i + 1]
            i += 2
        end
    end
    return parsed
end

function require_arg(args::Dict{String,String}, key::String)::String
    if !haskey(args, key)
        error("Missing required argument --$(key)")
    end
    return args[key]
end

function variance_1d(values::AbstractVector{<:Real})::Float64
    n = length(values)
    if n == 0
        return 0.0
    end
    mean_value = 0.0
    @inbounds for value in values
        mean_value += Float64(value)
    end
    mean_value /= n
    acc = 0.0
    @inbounds for value in values
        delta = Float64(value) - mean_value
        acc += delta * delta
    end
    return acc / n
end

function diff_vector(values::AbstractVector{<:Real})::Vector{Float64}
    n = length(values)
    if n <= 1
        return Float64[]
    end
    out = Vector{Float64}(undef, n - 1)
    @inbounds for i in 1:(n - 1)
        out[i] = Float64(values[i + 1]) - Float64(values[i])
    end
    return out
end

function sanitize_value(value::Real)::Float64
    x = Float64(value)
    if isnan(x)
        return 0.0
    end
    if x == Inf
        return 1.0e6
    end
    if x == -Inf
        return -1.0e6
    end
    return clamp(x, -1.0e6, 1.0e6)
end

function sanitized_vector(values::AbstractVector{<:Real})::Vector{Float64}
    out = Vector{Float64}(undef, length(values))
    @inbounds for i in eachindex(values)
        out[i] = sanitize_value(values[i])
    end
    return out
end

function hjorth_channel(values::AbstractVector{<:Real}, cfg::HjorthConfig)::NTuple{3,Float64}
    clean_values = sanitized_vector(values)
    activity = variance_1d(clean_values)
    d1 = diff_vector(clean_values)
    if cfg.derivative_scale_by_fs
        @inbounds for i in eachindex(d1)
            d1[i] *= cfg.fs
        end
    end
    var_d1 = variance_1d(d1)
    mobility = sqrt(var_d1 / (activity + cfg.eps))

    d2 = diff_vector(d1)
    if cfg.derivative_scale_by_fs
        @inbounds for i in eachindex(d2)
            d2[i] *= cfg.fs
        end
    end
    var_d2 = variance_1d(d2)
    mobility_d1 = sqrt(var_d2 / (var_d1 + cfg.eps))
    complexity = mobility_d1 / (mobility + cfg.eps)
    return (activity, mobility, complexity)
end

function hjorth_window(window::AbstractMatrix{<:Real}, cfg::HjorthConfig)::Vector{Float64}
    n_channels = size(window, 1)
    out = Vector{Float64}(undef, n_channels * 3)
    @inbounds for ch in 1:n_channels
        activity, mobility, complexity = hjorth_channel(view(window, ch, :), cfg)
        offset = (ch - 1) * 3
        out[offset + 1] = activity
        out[offset + 2] = mobility
        out[offset + 3] = complexity
    end
    return out
end

function segment_hjorth(data::AbstractMatrix{<:Real}, cfg::HjorthConfig)::Matrix{Float64}
    n_samples = size(data, 2)
    if cfg.window_samples <= 0 || cfg.step_samples <= 0
        error("window_samples and step_samples must be positive")
    end
    if n_samples < cfg.window_samples
        return zeros(Float64, 0, size(data, 1) * 3)
    end

    starts = collect(1:cfg.step_samples:(n_samples - cfg.window_samples + 1))
    out = Matrix{Float64}(undef, length(starts), size(data, 1) * 3)
    @inbounds for (row_idx, start_idx) in enumerate(starts)
        stop_idx = start_idx + cfg.window_samples - 1
        out[row_idx, :] .= hjorth_window(view(data, :, start_idx:stop_idx), cfg)
    end
    return out
end

function main()::Nothing
    args = parse_args(ARGS)
    input_path = require_arg(args, "input-csv")
    output_path = require_arg(args, "output-csv")
    fs = parse(Int, get(args, "fs", "500"))
    window_samples = parse(Int, require_arg(args, "window-samples"))
    step_samples = parse(Int, require_arg(args, "step-samples"))
    derivative_scale_by_fs = lowercase(get(args, "derivative-scale-by-fs", "false")) in ["1", "true", "yes"]
    eps = parse(Float64, get(args, "eps", "1e-12"))

    data = readdlm(input_path, ',', Float64)
    if ndims(data) != 2
        error("Expected 2D CSV matrix")
    end
    cfg = HjorthConfig(fs, window_samples, step_samples, derivative_scale_by_fs, eps)
    features = segment_hjorth(data, cfg)
    writedlm(output_path, features, ',')
    return nothing
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
