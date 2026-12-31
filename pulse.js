(() => {
  const stage = document.querySelector("#blood");
  const flow = stage.querySelector(".flow");
  const title = stage.querySelector("h2");
  const outline = stage.querySelector(".lettering path");
  const masters = {"Blood":{"B":[[27,0,27,0,27,0,27,0,27,0,27,373,27,746,157.5,746,288,746,354,746,400.875,735.875,416.5,732.5,430,728,457,719,476.625,704.625,496.25,690.25,508.5,670.5,514.625,660.625,519.219,649.156,533,614.75,533,566,533,518,523.5,486,514,454,490.5,435,467,416,424,404.5,381,393,314,386,391,376,439.5,361,488,346,514,323.5,540,301,550,270,560,239,560,197,560,150,547.5,113.5,535,77,504.5,51.5,474,26,421.5,13,369,0,288,0],[223,155,228,155,233,155,276,155,302.5,158.5,311.333,159.667,318.667,161.444,333.333,165,342,171,350.667,177,355.556,185.222,358,189.333,359.5,194,364,208,364,230,364,256,349.556,272.444,342.333,280.667,331.5,286.5,320.667,292.333,305,296.222,273.667,304,223,304],[223,458,264,458,290.5,462.5,303.75,464.75,313.625,469.375,323.5,474,330,481,343,495,343,524,343,538,340,550,337,562,327,571,317,580,296,585.5,275,591,239,591,231,591,223,591]],"L":[[27,0,27,0,27,0,27,0,27,0,27,334.5,27,669,27,669,27,669,27,669,27,669,125,707.5,223,746,223,746,223,746,223,746,223,746,223,450.5,223,155,300,155,377,155,377,155,377,155,377,155,377,155,377,155,377,155,377,155,377,155,377,155,377,155,415.5,77.5,454,0]],"O":[[299,755,363,755,410.36,742.84,422.2,739.8,433,736,465.4,724.6,490.06,704.2,506.5,690.6,519.5,673,532.5,655.4,542.54,633.08,557.6,599.6,566,555.5,568.8,540.8,571.04,524.68,580,460.2,580,373.0,580,290.6,570.08,227.4,567.6,211.6,564.5,197,555.2,153.2,539.42,119.3,528.9,96.7,515.5,78.5,502.1,60.3,485.5,46.02,460.6,24.6,428.5,12,417.8,7.8,406.2,4.44,359.8,-9.0,299,-9,237.4,-9,190.84,4.44,179.2,7.8,168.5,12.0,136.4,24.6,111.5,46.02,94.9,60.3,81.5,78.5,68.1,96.7,57.58,119.3,41.8,153.2,32.5,197,29.4,211.6,26.92,227.4,17,290.6,17,373,17,460.2,25.96,524.68,28.2,540.8,31,555.5,39.4,599.6,54.46,633.08,64.5,655.4,77.5,673,90.5,690.6,106.94,704.2,131.6,724.6,164,736,174.8,739.8,186.68,742.84,234.2,755,299,755],[302,600,300,600,293.5,583.5,292.2,580.2,290.78,576.44,285.1,561.4,277.5,539,273.7,527.8,269.82,515.72,264,497.6,258,477.5,252,457.4,246.54,436.76,242.9,423,239.5,409,232.7,381,227.82,355.88,226.6,349.6,225.5,343.5,220,313,220,292,220,259,225.906,232.188,227.875,223.25,230.5,215,235.75,198.5,242.75,185.75,249.75,173,258.5,164,262.875,159.5,267.594,156.125,281.75,146,299,146,315.5,146,329.469,156.125,334.125,159.5,338.5,164,347.25,173,354.25,185.75,361.25,198.5,366.5,215,369.125,223.25,371.094,232.188,377,259,377,292,377,313,372,343.5,371,349.6,369.88,355.88,365.4,381,359,409,355.8,423,352.44,436.76,347.4,457.4,342,477.5,336.6,497.6,331.38,515.72,327.9,527.8,324.5,539,317.7,561.4,312.18,576.44,310.8,580.2,309.5,583.5,303,600,302,600]],"D":[[27,0,27,0,27,0,27,0,27,0,27,373,27,746,171,746,315,746,381,746,426.5,732.5,472,719,501.5,694,531,669,547,635,563,601,570,559.5,577,518,578.5,470.5,580,423,580,373,580,283,569,214,565.333,191,559.722,170.333,548.5,129,529.5,97,510.5,65,481.056,43.444,466.333,32.667,449,24.5,397,0,315,0],[223,155,252.4,155,276.76,162.56,282.85,164.45,288.625,166.812,298.25,170.75,307,176,314,180.2,320.36,185.46,329.9,193.35,338,203.625,346.1,213.9,352.76,226.56,357.2,235,361,244.5,365.75,256.375,369.312,270.344,371.45,278.725,373.16,287.86,380,324.4,380,373,380,407.4,375.52,439.56,374.4,447.6,373,455.5,368.8,479.2,361.72,499.66,357,513.3,351,525.5,345,537.7,337.56,547.82,326.4,563,312,573.5,307.2,577,302,579.8,281.2,591,254,591,238.5,591,223,591]]},"Blood Mono":{"B":[[68,0,68,0,68,0,68,0,68,0,68,352,68,704,181.5,704,295,704,348.25,704,388.188,693.375,401.5,689.833,413.333,685.111,437.0,675.667,454.75,661.5,472.5,647.333,484.333,628.444,490.25,619,494.688,608.375,508,576.5,508,534,508,492,501.5,462.5,495,433,478,413.5,461,394,430.5,382.5,400,371,352,365,408,355,443.5,340.5,479,326,498,305,517,284,524.5,255,532,226,532,186,532,142,521,107.5,510,73,483.5,49,457,25,411,12.5,365,0,295,0],[198,115,214,115,230,115,275.75,115,308.562,119.781,319.5,121.375,329,123.5,348,127.75,361.875,135.125,375.75,142.5,384.5,153,388.875,158.25,392.156,164.375,402,182.75,402,209,402,243,381.5,263.5,371.25,273.75,354.875,281.375,338.5,289,316,294,271,304,198,304],[198,418,261.333,418,302.222,426.889,322.667,431.333,337.5,438,352.333,444.667,362.222,454.111,382,473,382,503,382,521,377,536.5,372,552,358,563.5,344,575,317.5,582,291,589,248,589,223,589,198,589]],"L":[[102,0,102,0,102,0,102,0,102,0,102,352,102,704,102,704,102,704,102,704,102,704,167,704,232,704,232,704,232,704,232,704,232,704,232,409.5,232,115,342.5,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,453,115,475.5,57.5,498,0]],"O":[[300,716,351.2,716,390.56,703.2,400.4,700,409.5,696,436.8,684,457.98,663.54,472.1,649.9,483.5,632.5,494.9,615.1,503.9,593.54,517.4,561.2,525.5,519.5,528.2,505.6,530.36,490.56,539,430.4,539,352,539,281.2,529.16,223.76,526.7,209.4,523.625,195.875,514.4,155.3,499.64,122.24,489.8,100.2,477.5,81.5,465.2,62.8,450.72,47.84,429,25.4,402.375,11.375,393.5,6.7,384.08,2.96,346.4,-12.0,300,-12.0,253.6,-12.0,216,2.96,206.6,6.7,197.75,11.375,171.2,25.4,149.6,47.84,135.2,62.8,123,81.5,110.8,100.2,101.04,122.24,86.4,155.3,77.25,195.875,74.2,209.4,71.76,223.76,62.0,281.2,62.0,352,62,430.4,70.32,490.56,72.4,505.6,75,519.5,82.8,561.2,96.18,593.54,105.1,615.1,116.5,632.5,127.9,649.9,142.02,663.54,163.2,684,190.5,696,199.6,700,209.44,703.2,248.8,716,300,716],[290,601,277.5,601,265.694,590.583,263.333,588.5,261,586,251.667,576,243.444,560.889,239.333,553.333,235.5,544.5,229.75,531.25,224.625,516.125,219.5,501,215,484,212,472.667,209.444,460.833,204.333,437.167,201,411.5,200.167,405.083,199.472,398.653,196,366.5,196,334,196,281.5,203.875,239.125,206.5,225,210,212,217,186,226.375,165.875,235.75,145.75,247.5,131.5,253.375,124.375,259.594,119.031,278.25,103,300,103,321.75,103,340.406,119.031,346.625,124.375,352.5,131.5,364.25,145.75,373.625,165.875,383,186,390,212,393.5,225,396.125,239.125,404,281.5,404,334,404,366.5,399.139,398.653,398.167,405.083,397,411.5,392.333,437.167,385.444,460.833,382,472.667,378,484,372,501,365.25,516.125,358.5,531.25,351,544.5,346,553.333,340.889,560.889,330.667,576,320,586,317.333,588.5,314.722,590.583,301.667,601,290,601]],"D":[[68,0,68,0,68,0,68,0,68,0,68,352,68,704,147,704,226,704,278.333,704,321.556,694.556,364.778,685.111,398.889,666.222,433,647.333,458,619,483,590.667,499.667,551.556,516.333,512.444,524.667,462.556,533,412.667,533,352,533,261.25,512.469,194.688,505.625,172.5,496.5,153,478.25,114,452,85.125,425.75,56.25,391.5,37.5,374.375,28.125,355.469,21.094,298.75,0,226,0],[198,115,246.8,115,281.84,123,290.6,125,298.5,127.5,311.667,131.667,322.889,137.5,331.867,142.167,339.6,147.9,351.2,156.5,360,167.5,368.8,178.5,375.52,192.38,380,201.633,383.556,212.167,388,225.333,391,240.5,392.8,249.6,394.24,259.52,400,299.2,400,352,400,389.6,396.16,424.32,395.2,433,394,441.5,390.4,467,382.84,489.26,377.8,504.1,371,517.5,364.2,530.9,354.92,541.98,341,558.6,321.5,570,315,573.8,307.68,576.84,278.4,589,236,589,217,589,198,589]]},"Blood Sans":{"B":[[70,0,70,0,70,0,70,0,70,0,70,358,70,716,209,716,348,716,405,716,453,703.5,469,699.333,483.556,693.944,512.667,683.167,536,667.5,559.333,651.833,575.556,632.611,583.667,623,590,612.5,609,581,609,543,609,506,600,476.5,591,447,568,426,545,405,503.5,391.5,462,378,397,371,472,361,519.5,346.5,567,332,593,310.5,619,289,628.5,259,638,229,638,189,638,144,624.5,109,611,74,579,49.5,547,25,490.5,12.5,434,0,348,0],[207,121,230.5,121,254,121,319.25,121,366.219,125.781,381.875,127.375,395.5,129.5,422.75,133.75,442.75,141,462.75,148.25,475.5,158.5,481.875,163.625,486.656,169.656,501,187.75,501,214,501,247,471.5,267.5,456.75,277.75,433.25,285.25,409.75,292.75,377.5,297.5,313,307,207,307],[207,427,300,427,359.5,438,389.25,443.5,411.25,451,433.25,458.5,447.5,468,476,487,476,511,476,528,468.5,543,461,558,440.5,570,420,582,381,588.5,342,595,280,595,243.5,595,207,595]],"L":[[70,0,70,0,70,0,70,0,70,0,70,358,70,716,70,716,70,716,70,716,70,716,138.5,716,207,716,207,716,207,716,207,716,207,716,207,418.5,207,121,360,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,513,121,535.5,60.5,558,0]],"O":[[380,728,442.4,728,494.88,711.68,508,707.6,520.5,702.5,558,687.2,588.84,663.8,609.4,648.2,627,629,644.6,609.8,658.84,587.32,680.2,553.6,694,512.5,698.6,498.8,702.28,484.4,717,426.8,717,358,717,294,701,237.68,697,223.6,692,210,677,169.2,654.62,135.06,639.7,112.3,621.5,92.5,603.3,72.7,582.54,56.42,551.4,32,514.5,15.5,502.2,10,489.44,5.6,438.4,-12.0,380,-12.0,320.8,-12,269.6,5.6,256.8,10.0,244.5,15.5,207.6,32,176.46,56.42,155.7,72.7,137.5,92.5,119.3,112.3,104.38,135.06,82,169.2,67,210,62,223.6,58,237.68,42,294,42,358,42,426.8,56.72,484.4,60.4,498.8,65,512.5,78.8,553.6,100.16,587.32,114.4,609.8,132,629,149.6,648.2,170.16,663.8,201,687.2,238.5,702.5,251,707.6,264.16,711.68,316.8,728,380,728],[364,607,342.333,607,320.667,595.889,316.333,593.667,312,591,294.667,580.333,278.667,564.556,270.667,556.667,263,547.5,251.5,533.75,241.25,518,231,502.25,222,484.5,216,472.667,210.889,460.5,200.667,436.167,194,410.5,192.333,404.083,190.944,397.681,184,365.667,184,334,184,283,199,241.5,204,227.667,210.278,215.167,222.833,190.167,240.5,170.5,258.167,150.833,279.833,137.167,290.667,130.333,302.5,125.0,338,109,380,109,421,109,456.5,125,468.333,130.333,479.167,137.167,500.833,150.833,518.5,170.5,536.167,190.167,548.722,215.167,555,227.667,560,241.5,575,283,575,334,575,365.667,565.625,397.681,563.75,404.083,561.5,410.5,552.5,436.167,539.5,460.5,533,472.667,525.5,484.5,514.25,502.25,501.75,518,489.25,533.75,475.5,547.5,466.333,556.667,457,564.556,438.333,580.333,419,591,414.167,593.667,409.417,595.889,385.667,607,364,607]],"D":[[70,0,70,0,70,0,70,0,70,0,70,358,70,716,177.5,716,285,716,356,716,414.5,706.5,473,697,519,678,565,659,599.25,629.625,633.5,600.25,656,560.5,678.5,520.75,689.75,470.125,701,419.5,701,358,701,265,673.438,197.312,664.25,174.75,652,155,627.5,115.5,592,86.25,556.5,57,510,38,486.75,28.5,461.062,21.375,384,0,285,0],[207,121,301,121,364.5,129,380.375,131,394.719,133.562,418.625,137.833,438.278,143.667,454,148.333,467,154,486.5,162.5,501.375,173.625,516.25,184.75,526.5,198.5,533.333,207.667,538.667,218.167,545.333,231.292,549.656,246.5,552.25,255.625,554,265.5,561,305,561,358,561,396,556,431,554.75,439.75,552.844,448.156,547.125,473.375,535.5,495.5,527.75,510.25,516.125,523.25,504.5,536.25,489,547.5,465.75,564.375,430.406,575.625,418.625,579.375,405.5,582.5,353,595,275,595,241,595,207,595]]},"Blood Serif":{"B":[[26,0,26,21,26,42,103,54,103,124,103,409,103,694,239.5,694,376,694,430,694,476.5,681.5,492,677.333,506.222,672,534.667,661.333,558,646,581.333,630.667,597.556,612,605.667,602.667,612,592.5,631,562,631,527,631,491,622,464,613,437,589,417.5,565,398,521.5,384,478,370,410,359,488,350,537,336,586,322,613,301,640,280,650,251,660,222,660,183,660,140,646.5,106,633,72,601.5,48,570,24,515,12,460,0,376,0],[248,71,269,71,290,71,350,71,392.844,77.469,407.125,79.625,419.5,82.5,444.25,88.25,462.375,98,480.5,107.75,492,121.5,497.75,128.375,502.062,136.469,515,160.75,515,196,515,241,488,268.5,474.5,282.25,453.125,292.375,431.75,302.5,402.5,309,344,322,248,322],[248,392,331.333,392,385.333,404,412.333,410,432,419,451.667,428,464.778,440.889,491,466.667,491,508,491,531,484,552,477,573,458.5,589,440,605,405,614,370,623,313,623,280.5,623,248,623]],"L":[[26,0,26,21,26,42,103,54,103,124,103,347,103,570,103,640,26,652,26,673,26,694,175,694,324,694,324,673,324,652,248,640,248,570,248,320.5,248,71,334.5,71,421,71,446,71,467.5,74.5,489,78,506,89,523,100,535,123.5,547,147,553,186,567.5,184,582,182,577.5,91,573,0]],"O":[[381,706,436,706,487,687.5,499.75,682.875,512.031,677.312,548.875,660.625,581.5,635.5,603.25,618.75,622.125,599.125,641,579.5,657,557,681,523.25,696.844,484.719,702.125,471.875,706.5,458.5,724,405,724,347,724,289,706.5,235.5,702.125,222.125,696.844,209.281,681,170.75,657,137,641,114.5,622.125,94.875,603.25,75.25,581.5,58.5,548.875,33.375,512.031,16.688,499.75,11.125,487,6.5,436,-12,381,-12,325,-12,274,6.5,261.25,11.125,248.969,16.688,212.125,33.375,179.5,58.5,157.75,75.25,138.875,94.875,120,114.5,104,137,80,170.75,64.156,209.281,58.875,222.125,54.5,235.5,37,289,37,347,37,405,54.5,458.5,58.875,471.875,64.156,484.719,80,523.25,104,557,120,579.5,138.875,599.125,157.75,618.75,179.5,635.5,212.125,660.625,248.969,677.312,261.25,682.875,274,687.5,325,706,381,706],[350,635,330,635,310.694,621.111,306.833,618.333,303,615,287.667,601.667,273.222,582.333,266,572.667,259,561.5,248.5,544.75,239.25,525.875,230,507,222,486,216.667,472,212.056,457.611,202.833,428.833,196.5,398.5,194.917,390.917,193.597,383.431,187,346,187,311,187,253,202,206.5,207,191,213.278,177,225.833,149,243.5,127,261.167,105,282.611,89.889,293.333,82.333,305,76.5,340,59,381,59,421,59,456,76.5,467.667,82.333,478.389,89.889,499.833,105,517.5,127,535.167,149,547.722,177,554,191,559,206.5,574,253,574,311,574,346,563,383.5,560.8,391,558.28,398.46,548.2,428.3,533,457.5,525.4,472.1,517.08,485.98,504.6,506.8,490.5,526,476.4,545.2,461.76,561.7,452,572.7,442,582.5,422,602.1,402.64,614.98,397.8,618.2,393,621,369,635,350,635]],"D":[[26,0,26,21,26,42,103,54,103,124,103,409,103,694,213.5,694,324,694,393,693.5,449.75,683.875,506.5,674.25,551,655.5,595.5,636.75,628.625,608.25,661.75,579.75,683.5,541.5,705.25,503.25,716.125,454.625,727,406,727,347,727,258.5,700.281,193.344,691.375,171.625,679.5,152.5,655.75,114.25,621.375,85.75,587,57.25,542,38.5,519.5,29.125,494.625,22.031,420,0.75,324,0],[248,71,334,71,393,80,407.75,82.25,421.094,85.188,443.333,90.083,461.667,96.889,476.333,102.333,488.5,109,506.75,119,520.875,132.125,535,145.25,545,161.5,551.667,172.333,556.889,184.667,563.417,200.083,567.688,217.844,570.25,228.5,572,240,579,286,579,347,579,391,574,432,572.75,442.25,570.875,452.094,565.25,481.625,554,507.5,546.5,524.75,535.375,539.875,524.25,555,509.5,568,487.375,587.5,454.844,600.531,444,604.875,432,608.5,384,623,311,623,279.5,623,248,623]]}};
  const sheets = [...flow.querySelectorAll("canvas")];
  const [back, front] = sheets.map(canvas => canvas.getContext("2d"));
  const cuts = stage.querySelector(".cuts");
  const tryLink = stage.querySelector(".try");
  const button = stage.querySelector("#pulse");
  const note = stage.querySelector("#pulse-note");
  const trace = button.querySelector(".trace use");
  const bpm = stage.querySelector("#bpm");
  const rate = stage.querySelector("#bpm-value");
  const wait = stage.querySelector("#interval");
  const steps = [...stage.querySelectorAll("[data-step]")];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const contrast = matchMedia("(forced-colors: active)");
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

  // These are the horizontal centres of the open spaces in BLOOD, in ems
  // from the beginning of the shaped word. The B uses its lower bowl.
  const cutsByName = {
    blood: ["Blood", .746, .289, 1.314, 1.911, 2.511],
    "blood-mono": ["Blood Mono", .704, .294, 1.500, 2.100, 2.700],
    "blood-sans": ["Blood Sans", .716, .342, 1.604, 2.363, 3.090],
    "blood-serif": ["Blood Serif", .694, .378, 1.652, 2.413, 3.203],
  };

  // Run the displayed Blood program. Keep an equivalent clock on browsers
  // without WebAssembly, or when a network or content policy blocks the module.
  const bump = x => Math.max(0, 1 - x*x) ** 3;
  let interval = n => n < 40 || n > 180 ? 0 : Math.floor(60000 / n);
  let pressure = p => bump((p - .22) * 5) + .38 * bump((p - .56) * 4);
  let duration, frame, last, drag, mesh, loading;
  let visible = false, paused = false, chosen = 0, beat = 0;
  let slowFrames = 0, lighter = false;

  async function startClock() {
    try {
      const response = await fetch(flow.dataset.module);
      if (!response.ok) throw new Error();
      const { instance } = await WebAssembly.instantiate(await response.arrayBuffer());
      instance.exports.__wasm_call_ctors?.();
      ({ interval, pressure } = instance.exports);
      flow.dataset.clock = "blood";
      tempo();
    } catch {
      flow.dataset.clock = "fallback";
    }
  }

  function tempo() {
    const value = bpm.valueAsNumber;
    duration = interval(value);
    rate.value = bpm.value;
    wait.value = duration;
    const unit = value + " beats per minute";
    bpm.setAttribute("aria-valuetext", unit);
    bpm.style.setProperty("--amount", (value - 40) / 1.4 + "%");
    button.querySelector(".tempo").textContent = value + " bpm";
    steps[0].disabled = value === 40;
    steps[1].disabled = value === 180;
  }

  // The live heading supplies its own baseline, kerning and size. During
  // a change, draw only the five compatible Bold outlines in its place.
  let change;
  function measure(withLetters = false) {
    const rect = flow.getBoundingClientRect();
    const word = title.getBoundingClientRect();
    const em = parseFloat(getComputedStyle(title).fontSize);
    const [name, cap, b, left, right, end] = cutsByName[stage.dataset.cut];
    const x = ems => word.left - rect.left + ems * em;
    const guide = [cap * em, x(b), x((left + b) * .557), x(left), x(right), x(end)];
    const result = { w: rect.width, h: rect.height, guide };
    if (withLetters) {
      const baseline = title.firstElementChild.getBoundingClientRect().top - rect.top;
      const range = document.createRange();
      result.letters = [...title.firstChild.data].map((letter, i) => {
        range.setStart(title.firstChild, i);
        range.setEnd(title.firstChild, i+1);
        const start = range.getBoundingClientRect().left - rect.left;
        return masters[name][letter].map(path => path.map((v, j) =>
          j % 2 ? baseline - v * em / 1000 : start + v * em / 1000));
      });
    }
    return result;
  }

  function finish() {
    change = null;
    flow.classList.remove("changing");
    outline.removeAttribute("d");
  }

  function drawLetters(word) {
    let d = "";
    for (const letter of word.letters) {
      for (const path of letter) {
        const [x, y, ...points] = path.map(v => Math.round(v * 100) / 100);
        d += "M" + x + " " + y + "Q" + points.join(" ") + "Z";
      }
    }
    outline.setAttribute("d", d);
  }

  function morph(now) {
    const { from, to } = change;
    change.start ??= now;
    const t = (now - change.start) / 640;
    if (t >= 1) {
      Object.assign(mesh, thread(to));
      finish();
      return;
    }
    // The leading edge reaches each letter, and the corresponding bend
    // of the thread, in reading order. Keep the current curves for reversals.
    const progress = from.letters.map((_, i) => {
      const u = clamp(t * 1.32 - .08 * i, 0, 1);
      return u * u * (3 - 2 * u);
    });
    const mix = (a, b, u) => a + u * (b-a);
    const guide = from.guide.map((v, i) => mix(v, to.guide[i], progress[i ? i-1 : 2]));
    const letters = from.letters.map((letter, i) => letter.map((path, j) =>
      path.map((v, k) => mix(v, to.letters[i][j][k], progress[i]))));
    change.current = { ...to, guide, letters };
    drawLetters(change.current);
    Object.assign(mesh, thread(change.current));
  }

  // A bundle of fine filaments twists around a curved centre line. Each
  // knot gives position, height, radius and rotation around the tangent.
  function thread({ w, h, guide }) {
    const [scale, b, open, left, right, end] = guide;
    const height = Math.min(h * .30, Math.max(h * .212, scale * .477));
    const points = [
      [-w*.17, -height*.67, height*.33, -.55],
      [0, -height*.162, height*.762, .33],
      [b, scale*.181, scale*.062, 1.77],
      [(open+b)*.5, -height*.183, height*.304, 2.18],
      [open, -height*.891, height*.454, 3.73],
      [left, -scale*.009, scale*.143, 4.763],
      [(left*.453+right*.547), height*.898, height*.391, 5.88],
      [right, scale*.084, scale*.101, 7.38],
      [(right+end)*.5, -height*.536, height*.44, 8.67],
      [end, -scale*.091, scale*.122, 10.924],
      [w, height*.463, height*.74, 12.398],
      [w*1.18, -height*.827, height*.28, 13.32],
    ];
    // Fixed subdivisions keep each mote on the same span as it stretches.
    const spans = [.17, .14, .10, .10, .10, .10, .10, .10, .10, .16, .18];
    const samples = [];
    for (let i = 0; i < points.length-1; i++) {
      const a = points[Math.max(0, i-1)], b = points[i];
      const c = points[i+1], d = points[Math.min(points.length-1, i+2)];
      const dx = c[0]-b[0];
      const n = Math.max(10, Math.ceil(w * spans[i] / 7));
      for (let j = 0; j < n; j++) {
        const t = j/n, u = 1-t;
        function sample(k) {
          const m = (c[k]-a[k]) * dx / (c[0]-a[0]) * (k === 1 && (i === 5 || i === 7) ? 1.53 : 1);
          const l = (d[k]-b[k]) * dx / (d[0]-b[0]) * (k === 1 && (i === 4 || i === 6) ? 1.53 : 1);
          return b[k]*(1+2*t)*u*u + c[k]*(1+2*u)*t*t + t*u*(u*m-t*l);
        }
        const px = b[0] + t*dx;
        if (px < -w*.12 || px > w*1.12) continue;
        samples.push({
          x: px, y: h/2 + sample(1), radius: sample(2), twist: sample(3), t: px/w,
          plane: i > 1 && i < 4 || i > 4 && i < 7 || i >= 9,
        });
      }
    }
    const bands = [];
    for (const p of samples) {
      if (!bands.length || bands.at(-1).front !== p.plane) {
        if (bands.length) bands.at(-1).points.push(p);
        bands.push({ front: p.plane, points: [] });
      }
      bands.at(-1).points.push(p);
    }
    return { samples, bands };
  }

  function geometry(word) {
    const {w,h} = word;
    const ratio = Math.min(devicePixelRatio, 2, Math.sqrt(1800000 / (w*h))) * (lighter ? .72 : 1);
    for (const canvas of sheets) {
      canvas.width = Math.round(w*ratio);
      canvas.height = Math.round(h*ratio);
    }
    for (const pen of [back, front]) {
      pen.setTransform(ratio, 0, 0, ratio, 0, 0);
      pen.lineJoin = "round";
      pen.lineCap = "round";
    }
    const count = clamp(Math.round(w*.055), 44, 90);
    const strands = [];
    const stride = lighter ? (count >= 60 ? 3 : 2) : 1;
    const factor = clamp(w/1240, .662, 1.31);
    for (let i = 0; i < count; i++) {
      if (i % stride && i !== count-1) continue;
      const s = 2*i/(count-1) - 1;
      const hot = (.5+.5*Math.cos(s*8.2+1.322))**3;
      const texture = .5 + .5*Math.sin(i*249.137);
      const ink = `rgb(${133+129*hot+62*texture} ${3+42*hot} ${17+41*hot})`;
      const width = (.59+texture*.99) * factor * (1 + .26 * (stride-1));
      strands.push({s, ink, width, offset: Math.sin(i*212)*.018});
    }
    // A repeatable scatter. More distant motes are smaller and slower.
    let seed = 4843;
    const random = () => ((seed = (Math.imul(seed, 1664525)+1013904223) >>> 0) / 4294967296);
    const cells = [];
    const motes = Math.round(w * (lighter ? .68 : 1.28));
    for (let i = 0; i < motes; i++) {
      const size = random()**3;
      cells.push({
        phase: random(), speed: .08 + random()*.099 + size*.039,
        s: (random()-.5)*2.4, spread: random()**2*(random()-.5)*1.66,
        radius: (.403+size*1.177)*factor, light: random() > .886,
      });
    }
    return { w, h, ...thread(word), strands, cells };
  }

  function ribbon(pen, points, color, width, offset) {
    pen.beginPath();
    for (const p of points) pen.lineTo(p.x, p.axis+p.r*offset-p.band*width);
    for (let i = points.length-1; i >= 0; i--) {
      const p = points[i];
      pen.lineTo(p.x, p.axis+p.r*offset+p.band*width);
    }
    pen.closePath();
    pen.fillStyle = color;
    pen.fill();
  }

  function paint() {
    if (!mesh || contrast.matches) return;
    const {w,h,samples,strands,cells,bands} = mesh;
    trace.setAttribute("stroke-dashoffset", 10 - (beat % 1) * 110);
    for (const pen of [back, front]) pen.clearRect(0, 0, w+1, h+1);
    for (const p of samples) {
      const wave = pressure((beat - 1.31*p.t + 2) % 1);
      const angle = p.twist + .511*Math.sin(beat*.883 - p.t*11) + .194*wave;
      const radius = p.radius * (1 + .196*wave);
      p.cy = p.y + p.radius*(.204*Math.sin(beat*1.266 - p.t*16) - .193*wave);
      p.fan = radius*Math.cos(angle);
      p.fold = radius*Math.sin(angle);
      p.ripple = radius*.111*Math.sin(beat*1.433 - p.t*20);
      p.axis = p.cy + .305*p.fold;
      p.band = .496 * Math.hypot(p.fan,p.fold*.36);
      p.r = radius;
      p.wave = wave;
    }
    for (const band of bands) {
      const ctx = band.front ? front : back;
      if (band.front) {
        for (let j=0; j<7; j++) ribbon(ctx, band.points, "#15080c0d", 1.003+j*.122, .114+j*.014);
      }
      ribbon(ctx, band.points, "#650011bb", .95, 0);
      ribbon(ctx, band.points, "#95000d", .724, -.016);
      ribbon(ctx, band.points, "#cd000f", .474, -.044);
    }
    for (const strand of strands) {
      const {s, ink, width, offset} = strand;
      for (const pen of [back, front]) {
        pen.lineWidth = width;
        pen.strokeStyle = ink;
        pen.beginPath();
      }
      const curl = .419*(1-s*s) + offset + .125*Math.sin(s*7.7);
      let prev = null;
      for (const p of samples) {
        const dy = s*p.fan + curl*p.fold + s*s*p.ripple;
        const z = (curl*p.fan - s*p.fold)/w;
        const x = p.x + z * .253 * (p.x-w/2);
        const y = p.cy + dy*(1+z);
        const pen = p.plane ? front : back;
        if (prev && pen !== prev) {
          prev.lineTo(x, y);
          pen.moveTo(x, y);
        } else pen.lineTo(x, y);
        prev = pen;
      }
      back.stroke();
      front.stroke();
    }
    const glint = front.createLinearGradient(0,0,w,0);
    for (let j=0; j<=24; j++) {
      const light = pressure((beat - 1.31*j/24 + 2)%1);
      glint.addColorStop(j/24, `rgb(255 87 63 / ${.54*light})`);
    }
    for (const band of bands) ribbon(band.front ? front : back, band.points, glint, .484, -.022);
    for (const light of [false, true]) {
      for (const ctx of [front, back]) {
        ctx.fillStyle = light ? "#ffb681cf" : "#ff2636cf";
        ctx.beginPath();
      }
      for (const cell of cells) {
        if (cell.light !== light) continue;
        const pos = ((cell.phase + beat*cell.speed)%1)*(samples.length-1);
        const n = Math.floor(pos), f = pos-n;
        const a = samples[n], b = samples[n+1];
        const x = a.x + (b.x-a.x)*f;
        const s = cell.s;
        const curl = .419*(1-s*s)+.125*Math.sin(s*7.7);
        const v = a.cy + s*a.fan + curl*a.fold + a.ripple*s*s + cell.spread*a.r;
        const y = v*(1-f) + (b.cy + s*b.fan + curl*b.fold + b.ripple*s*s + cell.spread*b.r)*f;
        const ctx = a.plane ? front : back;
        const r = cell.radius*(.89+.33*a.wave);
        ctx.moveTo(x+r, y);
        ctx.arc(x, y, r, 0, Math.PI*2);
      }
      front.fill();
      back.fill();
    }
  }

  function canMove() {
    return visible && !motion.matches && !contrast.matches && !document.hidden && !stage.inert;
  }

  function play(now) {
    frame = null;
    if (!canMove()) return;
    if (!paused && last != null) {
      const elapsed = Math.max(0, now-last);
      beat += Math.min(100, elapsed)/duration;
      // Ease sustained rasterization pressure without touching the type,
      // changing the clock or making a single dropped frame change the art.
      if (!lighter && !change) {
        slowFrames = elapsed > 48 ? slowFrames + 1 : 0;
        if (slowFrames === 12) {
          lighter = true;
          mesh = geometry(measure());
        }
      }
    }
    last = now;
    if (change) morph(now);
    paint();
    if (!paused || change) frame = requestAnimationFrame(play);
  }

  function sync() {
    cancelAnimationFrame(frame);
    last = frame = null;
    if (change && !canMove()) finish();
    if (!back || !front || contrast.matches) {
      button.hidden = true;
      flow.classList.remove("live");
      return;
    }
    button.hidden = false;
    flow.classList.add("live");
    button.classList.toggle("still", paused || motion.matches);
    const action = motion.matches ? "Step through pulse" : paused ? "Play pulse" : "Pause pulse";
    button.setAttribute("aria-label", action);
    button.title = action;
    note.textContent = (motion.matches ? "Activate to step through the stills." : "Click the word to pause or resume.") +
      " Drag across it to adjust the pulse. Use the slider in Blood Sans to set a precise rate.";
    if (!visible || document.hidden || stage.inert) return;
    if (!flow.clientWidth || !flow.clientHeight) return;
    const word = measure();
    slowFrames = 0;
    if (motion.matches || !mesh || word.w !== mesh.w || word.h !== mesh.h) lighter = false;
    if (change && (word.w !== change.to.w || word.h !== change.to.h)) finish();
    mesh = geometry(change?.current || word);
    paint();
    if (canMove() && (!paused || change)) frame = requestAnimationFrame(play);
  }

  function toggle() {
    if (motion.matches) beat += .25;
    else paused = !paused;
    sync();
  }

  function underline() {
    const selected = cuts.querySelector('[aria-pressed="true"]');
    cuts.style.setProperty("--offset", selected.offsetLeft + "px");
    cuts.style.setProperty("--length", selected.offsetWidth + "px");
  }

  async function select(cut) {
    const ticket = ++chosen;
    const key = cut.dataset.cut;
    const [family] = cutsByName[key];
    if (document.fonts?.size) {
      try {
        await document.fonts.load(`700 64px "${family}"`);
      } catch {
        cut.disabled = true;
        return;
      }
    }
    if (chosen !== ticket || stage.dataset.cut === key) return;
    const [current] = cutsByName[stage.dataset.cut];
    const ready = document.fonts?.check(`700 64px "${current}"`) && masters[family] && masters[current];
    const from = ready && canMove() && back && front && (change?.current || measure(true));
    stage.dataset.cut = key;
    if (from) {
      change = { from, current: from, to: measure(true) };
      drawLetters(from);
      flow.classList.add("changing");
    }
    for (const option of cuts.children) option.setAttribute("aria-pressed", option === cut);
    cuts.classList.add("moving");
    underline();
    tryLink.dataset.family = key;
    tryLink.querySelector("span").textContent = "Try " + (key === "blood" ? "Blood" : cut.textContent);
    sync();
  }

  for (const cut of cuts.children) cut.addEventListener("click", () => select(cut));
  cuts.hidden = false;
  new ResizeObserver(underline).observe(cuts);
  underline();
  button.addEventListener("click", toggle);
  bpm.addEventListener("input", tempo);
  for (const step of steps) step.addEventListener("click", () => {
    bpm.stepUp(Number(step.dataset.step));
    tempo();
  });
  bpm.parentElement.hidden = false;
  tempo();

  flow.addEventListener("pointerdown", e => {
    if (!flow.classList.contains("live") || !e.isPrimary || e.button) return;
    flow.setPointerCapture(e.pointerId);
    drag = { id: e.pointerId, start: e.clientX, bpm: bpm.valueAsNumber, moved: false };
  });
  flow.addEventListener("pointermove", e => {
    if (drag?.id !== e.pointerId) return;
    const dx = e.clientX - drag.start;
    if (!drag.moved && Math.abs(dx) < 5) return;
    drag.moved = true;
    bpm.value = Math.round(drag.bpm + dx*210/flow.clientWidth);
    tempo();
    if (paused || motion.matches) {
      beat = bpm.valueAsNumber/23;
      paint();
    }
  });
  flow.addEventListener("pointerup", e => {
    if (drag?.id === e.pointerId && !drag.moved) toggle();
    drag = null;
  });
  flow.addEventListener("lostpointercapture", () => drag = null);
  const onView = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) loading ||= startClock();
      if (entry.target === flow) {
        visible = entry.isIntersecting;
        sync();
      }
    }
  });
  onView.observe(flow);
  onView.observe(bpm);
  const size = new ResizeObserver(() => { if (visible) sync(); });
  size.observe(flow);
  size.observe(title);
  // Reversing a collection switch can reactivate a still-visible stage.
  new MutationObserver(() => {
    if (!stage.inert && visible) sync();
  }).observe(stage, { attributeFilter: ["inert"] });
  stage.addEventListener("retire", () => {
    visible = false;
    drag = mesh = null;
    sync();
  });
  document.addEventListener("visibilitychange", sync);
  motion.addEventListener("change", sync);
  contrast.addEventListener("change", sync);
})();
